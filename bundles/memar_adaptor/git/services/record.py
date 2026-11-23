#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import argparse
from ._edge import guarded
from importlib import import_module
from pathlib import Path
from ._record import cmd_record
from ._lock import LOCK_NOTE

@guarded
def record(*, repository: Path, branch: str, manifest: Path, message_file: Path,
           replace: tuple[Path, ...] | None = None, replace_file: Path | None = None) -> None:
    cmd_record(repository, branch, manifest, tuple(str(path) for path in (replace or ())), message_file, replace_file)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(record, name='record', summary=argparse.SUPPRESS,
            description=f"Write one commit on the branch BRANCH of the repository, holding the files\nthe manifest lists, and leave HEAD, the shared index, the working tree and\nevery other branch exactly as they are. BRANCH is made, with no parent, if it\ndoes not exist; it may not be the branch checked out. The manifest is a file\nof lines, each BRANCH-PATH, a tab, and SOURCE-FILE: the file's bytes are put\nat that path as they are, with no line-ending or other conversion. Each\n--replace folder is emptied first, so the commit holds that folder as the\nmanifest gives it. A result the branch already holds makes no commit and\nsays so. It prints the branch's tip, never pushes, and never reads the\nfolder it runs from.\n\n{LOCK_NOTE}",
            help={'repository': 'the repository to act on, by a folder in it; the folder this runs from is never read', 'branch': 'the branch to commit on, made if it is missing', 'manifest': 'a file of BRANCH-PATH, a tab, SOURCE-FILE lines, in UTF-8; write it with a file tool', 'replace': "a folder of the branch to empty before the manifest's files are put in; may be given more than once", 'replace_file': 'a file of folders of the branch to empty, one per line, in UTF-8; for more folders than a command line holds', 'message_file': 'the commit message, read from a file (write it with a file tool)'}),
)
