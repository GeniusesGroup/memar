#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import subprocess
import sys
from pathlib import Path
from ..errors.errors import GitFailed, PathAbsent
from ._edge import guarded
from ._run import in_repo, repository_root, run_captured, run_git

def cmd_remove(repository: Path, paths: list[Path]) -> None:
    root = repository_root(repository)
    trashed = import_module('bundles.memar_adaptor.fs.services.trash')
    fs_errors = import_module('bundles.memar_adaptor.fs.errors.errors')
    for path in paths:
        named = in_repo(path, root)
        if not (root / named).exists() and (not _tracked(named, root)):
            raise PathAbsent(f'path does not exist and is not tracked: {path}')
        if (root / named).exists():
            try:
                trashed.trash([root / named])
            except fs_errors.Error as failure:
                raise GitFailed(f'trashing {named} failed: {failure}') from None
        run_git(['add', '-u', '--', named], root)
        print(f'removed (trashed + staged): {named}\nDo not use git rm — recovery from it is hard.', file=sys.stderr)

def _tracked(path: str, root: Path) -> bool:
    return run_captured(['ls-files', '--error-unmatch', path], cwd=root).returncode == 0

@guarded
def remove(paths: tuple[Path, ...], /, *, repository: Path) -> None:
    cmd_remove(repository, paths)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(remove, name='remove', summary='trash working-tree path then git add -u (never git rm)',
            description='Stop tracking each PATH without deleting it: the file goes to the recycle\nbin, so it is still there if it turns out to be needed, and its\ndisappearance is staged. This is the retirement verb for tracked paths;\ndo not call fs_trash on them first. Close the staged disappearance with\nthe task\'s commit; after that commit the path must not still show as\ndeleted in the working tree.',
            help={'paths': 'paths to remove, relative to the repository or absolute', 'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read'}),
)
