#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import sys
from pathlib import Path
from ..errors.errors import NotConfirmed, NotNamed
from ._edge import guarded
from ._run import in_repo, repository_root, run_git
DISCARD_CONFIRM = 'DISCARD-UNCOMMITTED'

def cmd_restore(repository: Path, paths: list[Path], confirm: str | None) -> None:
    if confirm != DISCARD_CONFIRM:
        raise NotConfirmed(f'refusing to discard uncommitted work.\nTo tidy status without losing WIP: commit, or run `memar git_stash --repository PATH`.\ngitignore does not hide tracked modifications.\nIrreversible discard requires --confirm {DISCARD_CONFIRM} (do not pass that casually).')
    if not paths:
        raise NotNamed('restore requires one or more paths')
    root = repository_root(repository)
    named = [in_repo(p, root) for p in paths]
    run_git(['restore', '--source=HEAD', '--worktree', '--'] + named, root)
    print(f'discarded working-tree changes for the named paths (confirmed {DISCARD_CONFIRM}).', file=sys.stderr)

@guarded
def restore(paths: tuple[Path, ...], /, *, repository: Path, confirm: str | None = None) -> None:
    cmd_restore(repository, paths, confirm)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(restore, name='restore', summary='refuse discard by default; needs --confirm DISCARD-UNCOMMITTED',
            description='Discard uncommitted changes to each PATH, and refuse unless --confirm is\ngiven: "tidy the status" is how uncommitted work is most often lost. If\nyou want the work set aside, `stash` is the command for that.',
            help={'paths': 'paths to discard changes of, relative to the repository or absolute', 'confirm': f'must be exactly {DISCARD_CONFIRM} to discard', 'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read'}),
)
