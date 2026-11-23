#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import sys
from pathlib import Path
from ..errors.errors import PathAbsent
from ._edge import guarded
from ._run import in_repo, repository_root, run_git

def cmd_rename(repository: Path, source: Path, destination: Path) -> None:
    root = repository_root(repository)
    named_source = in_repo(source, root)
    named_destination = in_repo(destination, root)
    if not (root / named_source).exists():
        raise PathAbsent(f'source does not exist: {source}')
    run_git(['mv', named_source, named_destination], root)
    print(f"renamed (index): {named_source} -> {named_destination}\nThe rename rides with the task's commit while git still detects it\nas a rename; an edit that breaks detection needs the rename committed first.", file=sys.stderr)

@guarded
def rename(source: Path, destination: Path, /, *, repository: Path) -> None:
    cmd_rename(repository, source, destination)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(rename, name='rename', summary="git mv for a tracked path; the rename rides with the task's commit",
            description='Move a tracked file or folder with `git mv`, so history follows it.',
            help={'source': 'the tracked path to move, relative to the repository or absolute', 'destination': 'where it goes, relative to the repository or absolute', 'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read'}),
)
