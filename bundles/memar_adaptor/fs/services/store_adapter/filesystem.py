#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping
from secrets import token_hex
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.spelling import parse, text
import json
import hashlib
import threading
import re
from importlib import import_module
from pathlib import Path
from typing import Any, Sequence
ADAPTER_NAME = 'filesystem'
_m_errors = import_module('bundles.memar_adaptor.fs.services.store_adapter.errors.errors')
_m_storage = import_module('bundles.memar_adaptor.fs.services.storage')
_m_codecs = import_module('modules-plugable.computer.memory.parts.formats.registry')
_m_graph_files = import_module('bundles.memar_adaptor.fs.services.store_adapter.graph_correspondence')
BadAddress = _m_errors.BadAddress
BadParameter = _m_errors.BadParameter
BadPartsFormat = _m_errors.BadPartsFormat
RootCollision = _m_errors.RootCollision
URI_Path = _m_storage.URI_Path
Storage_Directory = _m_storage.Storage_Directory
Storage_File = _m_storage.Storage_File
directory_at = _m_storage.directory_at
MEMORY_ROOT_KEY = 'filesystem-memory-root'
PARTS_FORMAT_KEY = 'memory-parts-format'
SHARD_THRESHOLD_KEY = 'filesystem-shard-threshold'
SHARD_PREFIX_KEY = 'filesystem-shard-prefix-length'
LEGACY_KEYS = {
    MEMORY_ROOT_KEY: 'files-memory-root',
    PARTS_FORMAT_KEY: 'files-body-codec',
    SHARD_THRESHOLD_KEY: 'files-shard-threshold',
    SHARD_PREFIX_KEY: 'files-shard-prefix-length',
}
DEFAULT_MEMORY_ROOT = '.agents/memar/memory'
DEFAULT_PARTS_FORMAT = 'json'
DEFAULT_SHARD_PREFIX = 4
META_FOLDER = '.files-store'
RECORD_ID_LENGTH = 16
SWAP_WAITS_AT_MOST = 60.0

def _id_segment(identity: bytes) -> str:
    try:
        return text(identity)
    except Identifier_Error_InvalidBytes:
        return identity.hex()

def _parse_id_segment(segment: str) -> bytes | None:
    try:
        return parse(segment)
    except Identifier_Error_InvalidValue:
        pass
    try:
        found = bytes.fromhex(segment)
    except ValueError:
        return None
    return found if len(found) == RECORD_ID_LENGTH else None

def _resolve_parts_format(name: str) -> Any:
    try:
        return _m_codecs.resolve(name)
    except _m_codecs.UnknownFormat:
        raise BadPartsFormat(name) from None

def is_record_key(address: object) -> bool:
    if not isinstance(address, bytes) or not RECORD_ID_LENGTH < len(address) <= RECORD_ID_LENGTH + 64:
        return False
    if address.startswith((b'\x01graph/core/v1/', b'\x00memar/')):
        return False
    if _m_graph_files.parse_graph_address(address) is not None:
        return False
    return re.fullmatch(rb'[a-z0-9]+(?:-[a-z0-9]+)*', address[RECORD_ID_LENGTH:]) is not None

class Filesystem_Memory_Path:

    def relative_path(self, address: bytes, shard_prefix_length: int=0, shard_enabled: bool=False) -> URI_Path:
        if not isinstance(address, bytes):
            raise BadAddress('an address that is not bytes')
        if is_record_key(address):
            identity = address[:RECORD_ID_LENGTH]
            leaf = _id_segment(identity)
            if shard_enabled and shard_prefix_length > 0:
                return URI_Path(f'{identity.hex()[:shard_prefix_length]}/{leaf}')
            return URI_Path(leaf)
        graph = _m_graph_files.parse_graph_address(address)
        if graph is not None and graph[0] in (_m_graph_files.TAG_COMPACT, _m_graph_files.TAG_IN_COMPACT):
            _tag, frm, _relation = graph
            leaf = _id_segment(frm)
            if shard_enabled and shard_prefix_length > 0:
                return URI_Path(f'{frm.hex()[:shard_prefix_length]}/{leaf}')
            return URI_Path(leaf)
        leaf = address.hex() if address else '_'
        return URI_Path(leaf)

    def file_identity(self, relative: str) -> tuple[bytes, bool] | None:
        parts = str(relative).strip('/').split('/')
        if not parts or parts == ['']:
            return None
        if len(parts) == 1:
            leaf = parts[0]
            shard = None
        elif len(parts) == 2:
            shard, leaf = parts
        else:
            return None
        if leaf == '_':
            return (b'', False) if shard is None else None
        identity = _parse_id_segment(leaf)
        if identity is not None:
            if shard is not None and identity.hex()[:len(shard)] != shard:
                return None
            return (identity, True)
        try:
            other = bytes.fromhex(leaf)
        except ValueError:
            return None
        if shard is not None and other.hex()[:len(shard)] != shard:
            return None
        return (other, False)

class _FairLock:

    def __init__(self) -> None:
        self._guard = threading.Condition(threading.Lock())
        self._next = 0
        self._serving = 0
        self._owner: int | None = None
        self._depth = 0

    def __enter__(self) -> '_FairLock':
        me = threading.get_ident()
        with self._guard:
            if self._owner == me:
                self._depth += 1
                return self
            ticket = self._next
            self._next += 1
            while ticket != self._serving:
                self._guard.wait()
            self._owner, self._depth = (me, 1)
        return self

    def __exit__(self, *_: Any) -> None:
        with self._guard:
            self._depth -= 1
            if self._depth == 0:
                self._owner = None
                self._serving += 1
                self._guard.notify_all()

@dataclass(frozen=True)
class _Snapshot:
    revision: bytes
    _medium: '_Medium'
    _values: Mapping[bytes, bytes]

    def keys(self) -> tuple[bytes, ...]:
        return tuple(self._values)

    def get(self, keys: Sequence[bytes]) -> tuple[bytes | None, ...]:
        return tuple(self._values.get(key) for key in keys)

@dataclass(frozen=True)
class _Limits:
    writes_per_batch: int | None = None
    bytes_per_batch: int | None = None
    bytes_per_value: int | None = None

class _Medium:
    capabilities = frozenset({'atomic_batch', 'durable', 'shared_between_processes'})
    limits = _Limits()

    def __init__(self, adapter: 'Filesystem_Memory_Binding') -> None:
        self.root = adapter.memory_root
        self.root.ensure()
        self.meta = self.root.directory(META_FOLDER).ensure()
        self.path = adapter.path
        self.codec = adapter.parts_format
        self.shard_threshold = adapter.shard_threshold
        self.shard_prefix_length = adapter.shard_prefix_length
        self.writer = self.meta.file('lock').lock(SWAP_WAITS_AT_MOST)
        self.reading = _FairLock()
        self.values: dict[bytes, bytes] = {}
        self.name = bytes.fromhex(token_hex(8))
        self.generation = 0
        try:
            with self.writer:
                self._load()
        except BaseException:
            self.writer.close()
            raise

    def _state_file(self) -> Storage_File:
        return self.meta.file('state')

    def _load(self) -> None:
        state = self._state_file()
        self.generation = 0
        if state.exists():
            held = state.get_fresh_file_data()
            if len(held) != 16:
                raise ValueError('the filesystem memory state is malformed')
            self.name = held[:8]
            self.generation = int.from_bytes(held[8:16], 'big')
        values: dict[bytes, bytes] = {}
        for relative, file in self.root.iter_files():
            text = str(relative)
            if text.startswith(META_FOLDER + '/') or '/' + META_FOLDER + '/' in f'/{text}/':
                continue
            parsed = self.path.file_identity(text)
            if parsed is None:
                continue
            identity, is_node = parsed
            body = file.get_fresh_file_data()
            if is_node:
                parts = self.codec.unpack(body)
                if parts is None:
                    raise _m_errors.BadBody(f'invalid node body at {text}')
                for at, value in _m_graph_files.restore_from_parts(identity, parts).items():
                    values[at] = value
            else:
                values[identity] = body
        _m_graph_files.apply_derived_graph(values)
        exact_graph = set()
        pending = set()
        journal = self._journal_file()
        if journal.exists():
            generation, pairs = self._decode_journal(journal.get_fresh_file_data())
            if generation > self.generation:
                pending = {at for at, _data in pairs}
        links = self.meta.directory('graph-entries')
        if links.exists():
            for name, file in links.iter_files():
                entry = json.loads(file.get_fresh_file_data().decode('ascii'))
                address, value = bytes.fromhex(entry['address']), bytes.fromhex(entry['value'])
                parsed = _m_graph_files.parse_graph_address(address)
                if (str(name) != hashlib.sha256(address).hexdigest() or parsed is None
                        or parsed[0] != _m_graph_files.TAG_COMPACT):
                    raise ValueError('the filesystem Graph entry metadata is malformed')
                previous = values.get(address)
                if previous is None or _m_graph_files.sides_to_json_bytes(previous) != _m_graph_files.sides_to_json_bytes(value):
                    if address in pending:
                        continue
                    raise ValueError('the filesystem Graph entry differs from its link metadata')
                values[address] = value
                exact_graph.add(address)
            _m_graph_files.apply_derived_graph(values, exact_graph)
        self._exact_graph = exact_graph
        self.values = values
        self._recover_journal()

    def snapshot(self) -> _Snapshot:
        with self.current():
            revision = self.name + self.generation.to_bytes(8, 'big')
            return _Snapshot(revision, self, MappingProxyType(dict(sorted(self.values.items()))))

    def commit(self, snapshot: _Snapshot, writes: Sequence[tuple[bytes, bytes]]) -> bool:
        if snapshot._medium is not self:
            raise ValueError('a snapshot belongs to a different filesystem medium')
        pairs = tuple(writes)
        if not pairs or any(not isinstance(key, bytes) or not isinstance(value, bytes) for key, value in pairs):
            raise ValueError('a filesystem commit requires byte keys and values')
        if len({key for key, _ in pairs}) != len(pairs):
            raise ValueError('a filesystem commit writes a key twice')
        with self.current():
            if snapshot.revision != self.name + self.generation.to_bytes(8, 'big'):
                return False
            self.write(pairs)
            return True

    @contextmanager
    def current(self):
        with self.writer:
            with self.reading:
                self.bring_up_to_date()
                yield

    def bring_up_to_date(self) -> None:
        state = self._state_file()
        if not state.exists():
            if self.generation == 0 and not self.values and not self._journal_file().exists():
                return
            self._load()
            return
        held = state.get_fresh_file_data()
        if len(held) != 16:
            raise ValueError('the filesystem memory state is malformed')
        name = held[:8]
        generation = int.from_bytes(held[8:16], 'big')
        if name == self.name and generation == self.generation and not self._journal_file().exists():
            return
        self._load()

    def _save_state(self) -> None:
        self._state_file().replace_bytes(self.name + self.generation.to_bytes(8, 'big'))

    def root_file_count(self) -> int:
        count = 0
        for relative, _file in self.root.iter_files():
            text = str(relative)
            if text.startswith(META_FOLDER + '/') or '/' + META_FOLDER + '/' in f'/{text}/':
                continue
            count += 1
        return count

    def shard_for(self, address: bytes) -> tuple[int, bool]:
        if self.shard_threshold is None:
            return (self.shard_prefix_length, False)
        enabled = self.root_file_count() >= self.shard_threshold
        return (self.shard_prefix_length, enabled)

    def file_for(self, address: bytes) -> Storage_File:
        length, enabled = self.shard_for(address)
        relative = self.path.relative_path(address, length, enabled)
        found = self.root.get_file_by_path(relative)
        if found.exists() or self.shard_threshold is None:
            return found
        unsharded = self.root.get_file_by_path(self.path.relative_path(address, length, False))
        if unsharded.exists():
            return unsharded
        sharded = self.root.get_file_by_path(self.path.relative_path(address, length, True))
        return sharded if enabled else unsharded

    def _journal_file(self) -> Storage_File:
        return self.meta.file('journal')

    def _encode_journal(self, generation: int, pairs: Sequence[tuple[bytes, bytes]]) -> bytes:
        return json.dumps({'generation': generation, 'pairs': [[at.hex(), data.hex()] for at, data in pairs]}, separators=(',', ':')).encode('ascii')

    def _decode_journal(self, raw: bytes) -> tuple[int, list[tuple[bytes, bytes]]]:
        body = json.loads(raw.decode('ascii'))
        return (int(body['generation']), [(bytes.fromhex(at), bytes.fromhex(data)) for at, data in body['pairs']])

    def _set_value(self, at: bytes, data: bytes) -> None:
        self.values[at] = bytes(data)

    def _apply_pairs(self, pairs: Sequence[tuple[bytes, bytes]]) -> None:
        by_file: dict[tuple[bytes, bool], list[tuple[bytes, bytes]]] = {}
        for at, data in pairs:
            graph = _m_graph_files.parse_graph_address(at)
            if graph is not None and graph[0] in (_m_graph_files.TAG_COMPACT, _m_graph_files.TAG_IN_COMPACT):
                _tag, frm, _relation = graph
                key = (frm, True)
            elif is_record_key(at):
                key = (at[:RECORD_ID_LENGTH], True)
            else:
                key = (at, False)
            by_file.setdefault(key, []).append((at, data))
        for (identity, is_node), group in by_file.items():
            sample = group[0][0]
            target = self.file_for(sample)
            if is_node:
                working = dict(self.values)
                for at, data in group:
                    working[at] = bytes(data)
                parts = _m_graph_files.collect_node_parts(working, identity, is_record_key)
                body, stored = self.codec.pack(parts)
                target.replace_bytes(body)
                for at, raw in _m_graph_files.restore_from_parts(identity, stored).items():
                    if at not in self._exact_graph:
                        self._set_value(at, raw)
                for at, data in group:
                    parsed = _m_graph_files.parse_graph_address(at)
                    if parsed is not None and parsed[0] == _m_graph_files.TAG_COMPACT:
                        links = self.meta.directory('graph-entries').ensure()
                        name = hashlib.sha256(at).hexdigest()
                        links.file(name).replace_bytes(json.dumps(
                            {'address': at.hex(), 'value': data.hex()}, separators=(',', ':')
                        ).encode('ascii'))
                        self._set_value(at, data)
                        self._exact_graph.add(at)
            else:
                data = bytes(group[-1][1])
                target.replace_bytes(data)
                self._set_value(identity, data)
        _m_graph_files.apply_derived_graph(self.values, self._exact_graph)

    def _recover_journal(self) -> None:
        journal = self._journal_file()
        if not journal.exists():
            return
        generation, pairs = self._decode_journal(journal.get_fresh_file_data())
        if self.generation < generation:
            self._apply_pairs(pairs)
            self.generation = generation
            self._save_state()
        journal.delete()

    def write(self, pairs: Sequence[tuple[bytes, bytes]]) -> None:
        working = dict(self.values)
        working.update(pairs)
        identities = set()
        for key, _ in pairs:
            graph = _m_graph_files.parse_graph_address(key)
            if graph is not None and graph[0] in (_m_graph_files.TAG_COMPACT, _m_graph_files.TAG_IN_COMPACT):
                identities.add(graph[1])
            elif is_record_key(key):
                identities.add(key[:RECORD_ID_LENGTH])
        for identity in identities:
            parts = _m_graph_files.collect_node_parts(working, identity, is_record_key)
            self.codec.pack(parts)
        generation = self.generation + 1
        journal = self._journal_file()
        journal.replace_bytes(self._encode_journal(generation, pairs))
        self._apply_pairs(pairs)
        self.generation = generation
        self._save_state()
        journal.delete()

    def close(self) -> None:
        self.writer.close()

class Filesystem_Memory_Binding:

    def __init__(self, project: str | Path, memory_root: str | Path | Storage_Directory | None=None, shard_threshold: int | None=None, shard_prefix_length: int=DEFAULT_SHARD_PREFIX, parts_format: Any | None=None, class_name: str='') -> None:
        self.class_name = class_name
        self.project = Path(project).resolve()
        if isinstance(memory_root, Storage_Directory):
            self.memory_root = memory_root
        else:
            relative = Path(memory_root) if memory_root is not None else Path(DEFAULT_MEMORY_ROOT)
            absolute = relative if relative.is_absolute() else self.project / relative
            self.memory_root = directory_at(absolute.resolve())
        self.shard_threshold = shard_threshold
        self.shard_prefix_length = shard_prefix_length
        if isinstance(parts_format, str):
            self.parts_format = _resolve_parts_format(parts_format)
        elif parts_format is not None:
            self.parts_format = parts_format
        else:
            self.parts_format = _resolve_parts_format(DEFAULT_PARTS_FORMAT)
        self.path = Filesystem_Memory_Path()
        self.resource_key = self.memory_root.resource_key()
        self._medium: _Medium | None = None

    def get_class(self) -> str:
        return self.class_name

    def get_memory_root(self) -> Storage_Directory:
        return self.memory_root

    def get_path(self) -> Filesystem_Memory_Path:
        return self.path

    def get_shard_threshold(self) -> tuple[int | None, bool]:
        return (self.shard_threshold, self.shard_threshold is not None)

    def get_shard_prefix_length(self) -> int:
        return self.shard_prefix_length

    def get_parts_format(self) -> Any:
        return self.parts_format

    def shard_for(self, address: bytes) -> tuple[int, bool]:
        return self._medium_of().shard_for(address)

    def file_at(self, address: bytes) -> Storage_File:
        return self._medium_of().file_for(address)

    def same_binding(self, other: 'Filesystem_Memory_Binding') -> bool:
        return isinstance(other, Filesystem_Memory_Binding) and self.resource_key == other.resource_key

    def _medium_of(self) -> _Medium:
        if self._medium is None:
            self._medium = _Medium(self)
        return self._medium

    def open_record(self, needs: Any) -> Any:
        record = import_module('modules-plugable.computer.memory.record.record')
        engine = None
        try:
            engine = _Medium(self)
            return record.Record.from_engine(engine, needs)
        except (ValueError, OSError, _m_errors.BadBody) as error:
            if engine is not None:
                engine.close()
            return _open_refused(error)

    def open_legacy_graph(self, needs: Any, layout: int) -> Any:
        graph = import_module('modules-plugable.math.graph.graph')
        engine = None
        try:
            engine = _Medium(self)
            _require_needs(engine, needs)
            return graph.Graph_Store.from_engine(engine, layout, identifier=None)
        except (ValueError, OSError, _m_errors.BadBody, graph.NotLayable, graph.Graph_Error_Refused, graph.Graph_Error_Changed) as error:
            if engine is not None:
                engine.close()
            return _open_refused(error)

    def open_graph(self, needs: Any, identifier: Any, runtime_bindings: Any, layout: Any = None) -> Any:
        if identifier is None or runtime_bindings is None:
            return _open_refused('a Graph identifier and runtime bindings are required')
        graph = import_module('modules.math.graph.graph')
        catalog = import_module('modules.math.graph.catalog')
        engine = None
        try:
            engine = _Medium(self)
            _require_needs(engine, needs)
            opened = graph.Graph_Store.from_engine(engine, identifier, runtime_bindings)
            catalog.Graph_Catalog.from_engine(engine).register_graph(identifier)
            return opened
        except (ValueError, OSError, _m_errors.BadBody, graph.Graph_Error, catalog.CatalogError) as error:
            if engine is not None:
                engine.close()
            return _open_refused(error)

    def close(self) -> None:
        if self._medium is not None:
            self._medium.close()
            self._medium = None

BindingError = (BadParameter, RootCollision)

def _require_needs(engine: _Medium, needs: Any) -> None:
    if needs is None:
        return
    entries = import_module('modules-plugable.computer.memory.record._entries')
    missing = needs.unmet(entries.Record_Entries(engine, is_record_key))
    if missing:
        raise ValueError('filesystem persistence needs ' + '; '.join(missing))

def _open_refused(error: object) -> Any:
    errors = import_module('bundles.memar.services.memory.errors.errors')
    return errors.OpenRefused(errors.OpeningRefusal.LESS_THAN_NEEDED, str(error))

def _resolve_root(project: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (project / path).resolve()

def bind(project: Path, class_name: str) -> Filesystem_Memory_Binding:
    preferences = import_module('modules.computer.software.edges.manifest.services.preferences')
    found: dict[str, dict[str, str]] = {}
    for key in (MEMORY_ROOT_KEY, SHARD_THRESHOLD_KEY, SHARD_PREFIX_KEY):
        values: dict[str, str] = {}
        for source_key in (LEGACY_KEYS[key], key):
            parsed = preferences.class_values_preference(Path(project), source_key)
            if parsed is None:
                raise BadParameter(f'`{source_key}` in {preferences.preferences_path(Path(project))} is not `class=value` pairs separated by commas, each class once')
            values.update(parsed)
        found[key] = values
    codec_values: dict[str, str] = {}
    for source_key in (LEGACY_KEYS[PARTS_FORMAT_KEY], PARTS_FORMAT_KEY):
        parsed = preferences.class_values_preference(Path(project), source_key)
        if parsed is None:
            raise BadParameter(f'`{source_key}` in {preferences.preferences_path(Path(project))} is not `class=value` pairs separated by commas, each class once')
        codec_values.update(parsed)
    if class_name in codec_values and codec_values[class_name] == '':
        raise BadParameter(f'an empty `{PARTS_FORMAT_KEY}` for `{class_name}`')
    codec_name = codec_values.get(class_name, DEFAULT_PARTS_FORMAT)
    parts_format = _resolve_parts_format(codec_name)
    root_text = found[MEMORY_ROOT_KEY].get(class_name, DEFAULT_MEMORY_ROOT)
    root = _resolve_root(Path(project), root_text)
    threshold_text = found[SHARD_THRESHOLD_KEY].get(class_name)
    threshold: int | None
    if threshold_text is None:
        threshold = None
    else:
        if not threshold_text.isdigit():
            raise BadParameter(f'{threshold_text!r} is not a whole number for `{SHARD_THRESHOLD_KEY}`')
        threshold = int(threshold_text)
    prefix_text = found[SHARD_PREFIX_KEY].get(class_name)
    if prefix_text is None:
        prefix = DEFAULT_SHARD_PREFIX
    else:
        if not prefix_text.isdigit() or int(prefix_text) < 1:
            raise BadParameter(f'{prefix_text!r} is not a positive whole number for `{SHARD_PREFIX_KEY}`')
        prefix = int(prefix_text)
    for other, bound in (preferences.memory_preference(Path(project)) or {}).items():
        if other == class_name:
            break
        if bound not in {ADAPTER_NAME, 'files'}:
            continue
        theirs_text = found[MEMORY_ROOT_KEY].get(other, DEFAULT_MEMORY_ROOT)
        theirs = _resolve_root(Path(project), theirs_text)
        if root == theirs:
            continue

        def _nests(one: Path, under: Path) -> bool:
            try:
                one.relative_to(under)
            except ValueError:
                return False
            return one != under
        if _nests(root, theirs) or _nests(theirs, root):
            raise RootCollision(f'the memory root of `{class_name}`, {root}, and that of `{other}`, {theirs}, nest')
    return Filesystem_Memory_Binding(Path(project), memory_root=root, shard_threshold=threshold, shard_prefix_length=prefix, parts_format=parts_format, class_name=class_name)
