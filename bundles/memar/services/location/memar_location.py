#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""bundles/memar/services/location/memar_location.py — where Memar lives on disk: the one home for location answers.

Every script that needs a Memar path — the checkout, the recorded root, the
scratch root, a task folder — asks here instead of recomputing it. One need,
one method: a second copy of any of these answers is a second truth about where
things are, and the two drift.

It also owns the names of the folders Memar keeps inside a checkout. Those were
spelled out in three files that each had a copy — the shelf the `memar` router
lives on, the bootstrap folder under `.agents/scripts`, the skill folder the app
layer copies, the extensions folder the editor layer writes — and a rename in
one would have left the others pointing at a folder that no longer exists. The
active command on PATH is the stable launcher under `MEMAR_APP` (see
`targets/python/release.py`), not a release `bin` folder or that router shelf.
"""
from __future__ import annotations

from importlib import import_module
import sys
from pathlib import Path
from machine.console import fail
from machine.env_location import recorded_repo_value
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
Host_Path = _m_fs_storage.Host_Path
URI_Path = _m_fs_storage.URI_Path

_m_repository = import_module("bundles.memar.services.location.repository")
_m_errors = import_module("bundles.memar.services.location.errors.errors")
is_memar_repository = _m_repository.is_memar_repository
enclosing_repository = _m_repository.enclosing_repository

# The folder Memar's own configuration lives in, relative to a checkout root.
AGENTS_DIRNAME = ".agents"
# TEMP_FOLDER: spelled once here. Module and lock scratch; never part of a record;
# install gitignores a folder of this name at any depth; a task folder's own temp/ is never archived.
TEMP_FOLDER = 'temp'
TEMP_DIRNAME = TEMP_FOLDER
# Live and archived task folders share this name under `.agents/` (owner, 2026-10-20):
# not under temp/, so a branch switch or clean cannot drop the work without git noticing.
TASKS_DIRNAME = 'tasks'
TASKS_DIRNAME = TASKS_DIRNAME  # older import name; same folder
PROJECT_TASKS_NAME = 'tasks.projects'
PROJECTS_LOG_NAME = 'projects.log'
SCRIPTS_RELATIVE = Path(AGENTS_DIRNAME) / 'scripts'
LAUNCHER_RELATIVE = Path('bundles') / 'memar_adaptor' / 'cli'
SKILL_RELATIVE = Path(AGENTS_DIRNAME) / 'skills' / 'memar'
EXTENSIONS_RELATIVE = Path(AGENTS_DIRNAME) / 'vscode' / 'extensions'
CONSUMER_README_RELATIVE = Path(AGENTS_DIRNAME) / 'memar' / 'README.md'
AGENTS_INDEX_RELATIVE = Path(AGENTS_DIRNAME) / 'README.md'
RECORDS_RELATIVE = Path(AGENTS_DIRNAME) / TASKS_DIRNAME
# Task trees live only on this branch. Agents never check it out, push it, or
# make it HEAD; services write it through `record` without touching the worktree.
RECORDS_BRANCH = 'memar'
PUBLISHED_REPOSITORY = 'GeniusesGroup/memar'
PUBLISH_BRANCH = 'main'
PUBLISHED_PAGES = f'https://github.com/{PUBLISHED_REPOSITORY}/blob/{PUBLISH_BRANCH}/'
MODULE_SKELETON = 'modules-plugable.knowledge.module-skeleton.services.module_ensure_folders'

def role_folders() -> tuple[str, ...]:
    """The role folders' names the module-skeleton profile declares; none when that pluggable module is absent.

    For the tools that walk a checkout and must not take a module's role folder
    for a module of its own (the router, the module-graph test). Imported only
    when asked, and the checkout's top must be on the search path.
    """
    import importlib
    try:
        return tuple(importlib.import_module(MODULE_SKELETON).ROLE_FOLDERS)
    except ModuleNotFoundError:
        return ()

PLUGABLE_ROOT = 'bundles'

def checkout_root(start: Path | None=None) -> Path:
    """The checkout a file is in: the parent of the nearest `bundles` folder above it.

    Found by that marker and not counted in levels, so a move of the file, to a
    deeper folder or a mirrored one, leaves the answer right; `start` defaults to
    this file, which stands in that folder. The nearest is taken because a bundle
    stands under it once. Code that cannot yet import this
    file (a test that must find the root to put it on the search path) repeats the
    marker search in one line.
    """
    here = Path(start if start is not None else __file__).resolve()
    for folder in here.parents:
        if folder.name == PLUGABLE_ROOT:
            return folder.parent
    fail(f'{here} stands under no {PLUGABLE_ROOT} folder, so no checkout is found from it.')
def memar_repository(working: Path | None=None, *, environ=None) -> Path:
    configured = recorded_repo_value() if environ is None else recorded_repo_value(environ)
    resolver = import_module('bundles.memar.services.location.services.resolve_memar_repo')
    try:
        return resolver.resolve_memar_repo(
            bool(configured),
            Path(configured) if configured else None,
            Path(working if working is not None else Path.cwd()),
        )
    except _m_errors.NoMemarRepository as error:
        fail(str(error))

def workspace_location(relative: URI_Path = URI_Path(''), working: Path | None=None, *, environ=None) -> Host_Path:
    """Resolve a workspace-relative address once, returning a typed host location."""
    root = memar_repository(working, environ=environ)
    return _m_fs_storage.host_path_at(root, relative)

_PROGRAM: tuple[str, ...] | None = None

def entry_program(script: str) -> tuple[str, ...]:
    if getattr(sys, 'frozen', False):
        return (sys.executable,)
    return (sys.executable, str(Path(script).resolve()))

def declare_program(command: tuple[str, ...]) -> None:
    global _PROGRAM
    _PROGRAM = tuple(command)

def program() -> tuple[str, ...]:
    if _PROGRAM is None:
        fail('no program is declared: the entry that started this process names itself with declare_program, and nothing is guessed.')
    return _PROGRAM

def _writable_dir(folder: Path) -> bool:
    import os
    try:
        folder.mkdir(parents=True, exist_ok=True)
        return os.access(folder, os.W_OK)
    except OSError:
        return False

def scratch_root(working: Path | None=None, *, environ=None) -> Path:
    """The one scratch root for locks and short-lived work: the repository temp folder."""
    root = workspace_location(URI_Path(TEMP_DIRNAME), working, environ=environ)
    if _writable_dir(root):
        return root
    fail(f'{root} is not writable; Memar scratch stays under the repository root and no machine-local fallback is used.')

def tasks_root() -> Path:
    """Retired: tasks are not folders. Prefer `RECORDS_BRANCH` via task_store.

    Still returns a path under scratch so old tests that mkdir under a patched
    root do not explode; services must not treat it as the task store.
    """
    root = scratch_root() / 'task-store-retired'
    root.mkdir(parents=True, exist_ok=True)
    return root

tasks_root = tasks_root

def legacy_tasks_root() -> Path:
    """The retired worktree path <root>/.agents/tasks/, for cutover trash only."""
    return workspace_location(URI_Path(RECORDS_RELATIVE.as_posix()))

def project_tasks_registry() -> Path:
    """The earlier file listing the project folders task folders were made in."""
    return workspace_location(URI_Path((RECORDS_RELATIVE / PROJECT_TASKS_NAME).as_posix()))

def projects_log() -> Path:
    """The registry of projects and their names: <root>/temp/projects.log.

    The one place a project's short name is turned into its folder, so no
    script keeps a default project or reads the calling folder. Asking for the
    path makes the missing temp folder and nothing else.
    """
    return workspace_location(URI_Path(f'{TEMP_DIRNAME}/{PROJECTS_LOG_NAME}'))

def task_dir(task_id: str, *, create: bool=False) -> Path:
    """Path handle for TASK_ID under the retired scratch tasks root — never cwd.

    Durable task trees live on `RECORDS_BRANCH` via task_store. This Path's
    `.name` is the id so callers that still pass a Path keep working; it is not
    the store. create=True only makes a scratch directory under tasks_root for
    tests that still write a disk-shaped fixture; it never lands a folder on the
    checkout root.
    """
    if not task_id or task_id in ('.', '..') or '/' in task_id or ('\\' in task_id):
        fail(f'refusing task id {task_id!r}: name one folder segment, not a path.')
    path = workspace_location(URI_Path(f'{TEMP_DIRNAME}/task-store-retired/{task_id}'))
    if create:
        path.mkdir(parents=True, exist_ok=True)
    return path
