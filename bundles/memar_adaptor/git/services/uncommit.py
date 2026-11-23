#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import re
import sys
from pathlib import Path
from ._index import index_from
from ._lock import LOCK_NOTE, lock_deadline, locks_free, once, patiently, shared_locks, stopped
from ..errors.errors import NotHead, NotNamed, NotOneParent, PublishedHistory
from ._edge import guarded
from ._run import plumb, repository_root
from ._staged import refuse_staged, upstream_holding
COMMIT_ID = re.compile('[0-9a-f]{7,40}')

def cmd_uncommit(repository: Path, expect: str) -> None:
    root = repository_root(repository)
    expected = expect.lower()
    if not COMMIT_ID.fullmatch(expected):
        raise NotNamed(f"--expect takes the commit's id as `git log` prints it, not {expect!r}")
    head = plumb(['rev-parse', 'HEAD'], root)
    if not head.startswith(expected):
        raise NotHead(f'HEAD is {head[:12]}, not {expect}; nothing was changed')
    parents = plumb(['rev-list', '--parents', '-n', '1', head], root).split()[1:]
    if len(parents) != 1:
        raise NotOneParent(f'{head[:12]} has {len(parents)} parents; this takes back only a commit with exactly one')
    parent = parents[0]
    upstream = upstream_holding(head, root)
    if upstream:
        raise PublishedHistory(f'{head[:12]} is already on {upstream[:12]} upstream; taking it back would rewrite published history')
    listed = plumb(['diff-tree', '-r', '--no-renames', '--name-only', '-z', parent, head], root)
    changed = [path for path in listed.split('\x00') if path]
    refuse_staged(changed, root, 'Nothing was changed.')
    unchanged = f'nothing was changed: HEAD is still {head}, and the shared index and the working tree are as they were.'
    deadline = lock_deadline()
    lock = locks_free(shared_locks(root), 'moving HEAD', deadline)
    if lock is not None:
        stopped(unchanged, f'{once(lock).capitalize()}, rerun the same command.', lock=lock)
    moved, lock = patiently(['update-ref', '-m', 'memar git_uncommit', 'HEAD', parent, head], root, deadline)
    if moved.returncode != 0:
        stopped(unchanged, f'{once(lock).capitalize()}, rerun the same command.', moved, lock)
    index_from(parent, head, changed, root, f'HEAD moved from {head} back to its parent {parent}', deadline)
    print(parent)
    print(plumb(['diff', '--stat', parent, head], root), file=sys.stderr)
    print(f"took back {head[:12]}; HEAD is {parent[:12]}. Its changes are in the working tree, unstaged; the shared index was reset for its {len(changed)} path(s) only, and whatever else was staged is still staged.\nIt is recoverable from git reflog as {head}: `git update-ref HEAD {head} {parent}` puts it back, and `git reset -q {head} -- PATH...` its paths' index entries.", file=sys.stderr)

@guarded
def uncommit(*, repository: Path, expect: str) -> None:
    cmd_uncommit(repository, expect)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(uncommit, name='uncommit', summary="take back the last unpushed commit; its changes stay in the tree, others' staging stays staged",
            description=f"Move HEAD back to the parent of the commit you name, which must be HEAD,\nhave one parent, and not be upstream yet. The working tree is left as it\nis, so the commit's changes show as unstaged edits; in the shared index\nonly that commit's paths go back to the parent, and anything else staged\nstays staged. A path of the commit holding a staged change of its own is\nrefused. The commit stays recoverable from git reflog, and the command\nprints how to put it back. It asks for the commit's id, so it never takes\nback one you did not mean.\n\n{LOCK_NOTE}",
            help={'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read', 'expect': 'the id of the commit to take back, as git log prints it; refused unless it is HEAD'}),
)
