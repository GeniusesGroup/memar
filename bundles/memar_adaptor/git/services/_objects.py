#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from typing import Sequence

git = import_module('bundles.memar_adaptor.git.git')

class Limits:

    writes_per_batch = None
    bytes_per_batch = None
    bytes_per_value = None

class Snapshot:

    def __init__(self, medium, revision, values):
        self._medium = medium
        self.revision = revision
        self._values = values

    def keys(self) -> tuple[bytes, ...]:
        return tuple(sorted(self._values))

    def get(self, keys: Sequence[bytes]) -> tuple[bytes | None, ...]:
        return tuple(self._values.get(key) for key in keys)

class GitObjects:

    def __init__(self, adapter):
        self._adapter = adapter
        self._medium = adapter._medium_of()
        self._snapshot = None
        self.capabilities = frozenset({
            'atomic_batch', 'durable', 'shared_between_processes',
            'leaves_working_tree_untouched',
        })
        self.limits = Limits()

    def snapshot(self) -> Snapshot:
        medium = self._medium
        with medium.reading:
            revision = medium.tip()
            if self._snapshot is not None and self._snapshot.revision == revision:
                return self._snapshot
            medium.bring_up_to_date(revision)
            blobs = dict(medium.blobs)
            wanted = sorted(set(blobs.values()))
            def load(missing):
                return {oid: data for oid, data in zip(missing, medium.contents(missing)) if data is not None}
            values = git.blob_content_cache.read(medium.repository, wanted, load)
            if any(oid not in values for oid in wanted):
                raise git.Lost('cat-file')
            self._snapshot = Snapshot(medium, revision, {key: values[oid] for key, oid in blobs.items()})
            return self._snapshot

    def commit(self, snapshot: Snapshot, writes: Sequence[tuple[bytes, bytes]]) -> bool:
        medium = self._medium
        if snapshot._medium is not medium:
            raise ValueError('snapshot belongs to another Git reference')
        with medium.writer:
            push = medium.publisher.pushing if medium.publisher is not None else None
            if push is not None:
                push.acquire()
            try:
                with medium.reading:
                    tip = medium.tip()
                    if tip != snapshot.revision:
                        return False
                    medium.bring_up_to_date(tip)
                    if all(medium.blobs.get(at) == medium.blob_id(data) for at, data in writes):
                        return True
                    when, prior, amend_parent = None, 0, ...
                    if tip is not None:
                        parent, when, ours = medium._commit_fields(tip)
                        acknowledged = medium.object_id(medium.published) if medium.publisher is not None else None
                        if ours and (medium.publisher is None or tip != acknowledged):
                            prior, amend_parent = medium.tip_writes, parent
                        else:
                            when = None
                commit = medium.write_objects(tip, writes, git._batch_message(writes, prior), when, amend_parent=amend_parent)
                swapped = medium.swap(commit, tip)
                if swapped == 'moved':
                    return False
                if swapped != 'ok':
                    raise git.Lost('update-ref')
                medium.tip_writes = prior + len(writes)
            finally:
                if push is not None:
                    push.release()
            with medium.reading:
                if medium.built and medium.tip_indexed == tip:
                    changed = {}
                    for at, data in writes:
                        oid = medium.blob_id(data)
                        changed[at] = oid
                    medium._apply(changed)
                    medium.tip_indexed = commit
                    if medium.unsaved >= git.INDEX_SAVED_AFTER:
                        medium.save_index()
            medium.maintain()
        if medium.publisher is not None:
            if self._adapter.publish == git.Publish.NOW.value:
                medium.publisher.push_once()
            else:
                medium.publisher.poke()
        return True

    def close(self) -> None:
        self._adapter.close()
