#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""bundles/memar/services/install/services/apps.py — the agent-app layer of `memar memar_install`: a pointer to the Memar skill written into local AI agent apps.

Does not write AGENTS.md — that is `install_project` (the https://agents.md/
project pointer).

An agent app does not get a copy of the skill. A copy goes stale the moment the
checkout's skill changes, and an agent reading an old one acts on rules that are
gone. What the app gets is one file, `SKILL.md`, that an app finds the skill by
— the frontmatter `name` and `description` — and whose body names the
checkout's skill file by its path on this machine, so the skill is one read
away, with `memar content_resolve_path` for a checkout moved since. The description is taken from
the checkout's skill each time the pointer is made, so the two cannot say
different things; the body names no rule, so it cannot fall behind one. Where
`memar` is not on PATH the pointer says so with the bootstrap commands
`install_project` publishes, imported from it so both name the same branch.

The checkout is the one the location variable names, which
`machine/env_location.py` is the one module that reads. This layer never copies
the repository anywhere. If the variable names no repository this layer says so
and points at the install step; it does not clone the repository to find one.

`warn_stale` is how a pointer that is not what the checkout would now write is
noticed: a description changed in the checkout, or a full copy of the skill left
by an earlier install. `memar memar_update` asks it through `bundles/memar/services/update/services/copies.py`
and relays its lines, one per stale pointer and none when every one matches, and
with `--apply` asks `into_apps` for the existing ones only, which rewrites only
those that differ — a full copy is moved to the trash and replaced by the
pointer. Its lines name `memar memar_update --apply` rather than this layer: a bare
`memar memar_install` would also write into the project the caller stands in.

Usage is the interface. Do not duplicate these recipes as prose catalogs.
"""
from __future__ import annotations
from importlib import import_module
_m_fs_trash = import_module('bundles.memar_adaptor.fs.services.fs_trash')
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
Host_Path = _m_fs_storage.Host_Path
URI_Path = _m_fs_storage.URI_Path
Storage_Directory = _m_fs_storage.Storage_Directory
host_path_at = _m_fs_storage.host_path_at
soft_delete = _m_fs_trash.soft_delete
import sys
from pathlib import Path
from machine.env_location import source_location
from bundles.memar.services.install.services.project import POSIX_BOOTSTRAP, WINDOWS_BOOTSTRAP
APP_DIRS = {'agents': URI_Path('.agents'), 'cursor': URI_Path('.cursor'), 'claude': URI_Path('.claude'), 'codex': URI_Path('.codex'), 'opencode': URI_Path('.config/opencode')}
POINTER_NAME = 'SKILL.md'
SKILL_RELATIVE = '.agents/skills/memar/SKILL.md'
POINTER_HEAD = '# Memar\nThis file points to the Memar skill; it is not the skill. `memar memar_install` wrote it, and `memar memar_update --apply` rewrites it.\n\n'
POINTER_BODY = f'Where that file is not there, run `memar content_resolve_path {SKILL_RELATIVE}` and load and follow the file it prints.\n\nIf `memar` is not on PATH, Memar is not available to this program yet. Run the bootstrap for your platform:\n\nWindows:\n\n```powershell\n{WINDOWS_BOOTSTRAP}\n```\n\nmacOS or Linux:\n\n```sh\n{POSIX_BOOTSTRAP}\n```\n'

def app_home(app: str) -> Host_Path:
    return host_path_at(Host_Path(Path.home()), APP_DIRS[app])

def skill_dest_for_app(app: str) -> Host_Path:
    return host_path_at(app_home(app), URI_Path('skills/memar'))

def skill_destinations(*, existing_only: bool, app: str | None) -> list[Host_Path]:
    if app is not None:
        app_dir = app_home(app)
        dest = skill_dest_for_app(app)
        if existing_only:
            if not Storage_Directory(dest).exists():
                sys.exit(f'error: no existing Memar skill pointer at {dest}')
            return [dest]
        if not Storage_Directory(app_dir).exists():
            sys.exit(f'error: {app} does not appear to be installed ({app_dir} is missing)')
        return [dest]
    dests = [skill_dest_for_app('agents')]
    for name in ('cursor', 'claude', 'codex', 'opencode'):
        app_dir = app_home(name)
        if Storage_Directory(app_dir).exists():
            dests.append(skill_dest_for_app(name))
    if existing_only:
        dests = [d for d in dests if Storage_Directory(d).exists()]
    seen: set[Host_Path] = set()
    unique: list[Host_Path] = []
    for dest in dests:
        if dest in seen:
            continue
        seen.add(dest)
        unique.append(dest)
    return unique

def skill_description(source: Host_Path) -> str:
    """The `description` entry of SOURCE's SKILL.md frontmatter, as written there, continuation lines included."""
    skill = host_path_at(source, URI_Path(POINTER_NAME))
    lines = _m_fs_storage.Storage_File(skill).get_file_data().decode('utf-8').splitlines()
    if not lines or lines[0].strip() != '---':
        sys.exit(f"error: {skill} has no frontmatter to take the skill's description from")
    entry: list[str] = []
    for line in lines[1:]:
        if line.strip() == '---':
            break
        if entry and line[:1] in (' ', '\t'):
            entry.append(line)
        elif entry:
            break
        elif line.startswith('description:'):
            entry.append(line)
    if not entry:
        sys.exit(f'error: {skill} has no description in its frontmatter')
    return '\n'.join(entry)

def pointer_text(source: Host_Path) -> str:
    """The SKILL.md an agent app gets: the checkout's name and description, and the way to the checkout's skill."""
    skill = host_path_at(source, URI_Path(POINTER_NAME)).as_posix()
    return f'---\nname: memar\n{skill_description(source)}\n---\n\n{POINTER_HEAD}Load and follow the Memar skill, the file `{skill}`. {POINTER_BODY}'

def pointer_current(dest: Host_Path, text: str) -> bool:
    """Whether DEST holds TEXT as its only file — no full copy, no other file beside it."""
    try:
        if Storage_Directory(dest).child_names() != (POINTER_NAME,):
            return False
        return _m_fs_storage.Storage_File(host_path_at(dest, URI_Path(POINTER_NAME))).get_file_data() == text.encode('utf-8')
    except OSError:
        return False

def write_pointer(text: str, dest: Host_Path, *, dry_run: bool) -> None:
    pointer = host_path_at(dest, URI_Path(POINTER_NAME))
    if dry_run:
        print(f'dry-run: write {pointer}:')
        for line in text.splitlines():
            print(f'    {line}')
        return
    Storage_Directory(Host_Path(dest.parent)).ensure()
    if Storage_Directory(dest).exists():
        soft_delete(dest)
    Storage_Directory(dest).ensure()
    _m_fs_storage.Storage_File(pointer).replace_bytes(text.encode('utf-8'))
    print(f'wrote skill pointer -> {pointer}')

def stale_copies(source: Host_Path) -> list[Host_Path]:
    """The skill folders already in agent apps that are not the pointer SOURCE would now write; none when SOURCE has no skill."""
    if not _m_fs_storage.Storage_File(host_path_at(source, URI_Path(POINTER_NAME))).exists():
        return []
    text = pointer_text(source)
    return [dest for dest in skill_destinations(existing_only=True, app=None) if not pointer_current(dest, text)]
REFRESH = 'memar memar_update --apply'

def checkout_skill() -> Host_Path:
    """The skill folder in the checkout the location variable names, which the pointer is made from.

    Asked of the module that owns the variable and refuses to guess when it
    names no repository, because a task that quietly put a checkout on the
    machine would produce a location nothing else agrees on.
    """
    return source_location(URI_Path('.agents/skills/memar'))

def warn_stale(source: Host_Path) -> None:
    """One line per stale pointer or full copy, naming the command that refreshes them."""
    for line in stale_lines(source):
        print(line)

def stale_lines(source: Host_Path) -> list[str]:
    """One request-owned line per stale pointer or full copy."""
    return [f'stale: the Memar skill at {dest} is not the pointer the checkout would write; refresh with: {REFRESH}'
            for dest in stale_copies(source)]

def into_apps(*, dry_run: bool=False, app: str | None=None, existing_only: bool=False) -> None:
    """Write the skill pointer into every agent app found, or into APP only, leaving one already current; with EXISTING_ONLY only where a skill folder exists."""
    dests = skill_destinations(existing_only=existing_only, app=app)
    if existing_only and (not dests):
        sys.exit('error: no existing Memar skill pointers found to update')
    source = checkout_skill()
    print(f'Memar resolves to {source_location(URI_Path(""))}')
    text = pointer_text(source)
    for dest in dests:
        if pointer_current(dest, text):
            print(f'already current: {dest}')
            continue
        write_pointer(text, dest, dry_run=dry_run)
