#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""editor_extension.py — the editor extensions this checkout ships, put where the editor reads them.

A Khayyam extension without Memar on the machine resolves nothing: it has no
location to read the documentation tree from. So installing the extension is
part of installing Memar, not a separate errand to remember afterwards.

It is copied out of the checkout the installer just settled on — the Memar that
was installed brings its own extension — and the folder name it lands under is
read from that extension's own manifest, so nothing here names an extension or
a version. A second run moves the installed folder to the trash and writes the
checkout's extension in its place, because the folder was the installer's own
copy and a change in the checkout has to reach the editor: skipping an existing
folder left a stale client running while the checkout held the new one, and the
editor showed the old behaviour with the new code on disk. The old folder goes
to the trash rather than being deleted, so a local edit can be taken back. So
the editor is brought to the checkout, every run.

Between runs the checkout keeps changing and the editor keeps the copy it was
given — a refactor once left the installed client calling a server that had
moved on. `stale_extensions` is how that is noticed: it asks, of each extension
this checkout ships, whether the editor's folder is missing or no longer what
copying would write, and `memar memar_update` is what asks it.

When extensions reach a marketplace this step changes shape, not purpose. A
marketplace install reaches the network and writes into somebody's editor, so it
has to be asked for; copying a folder the installer already put on the machine
is a different kind of act, and that is the whole of the difference.
"""
from __future__ import annotations
from importlib import import_module
_m_copy_excluded = import_module('bundles.memar.services.machine.copy_excluded')
NEVER_COPIED = _m_copy_excluded.NEVER_COPIED
_m_fs_copy = import_module('bundles.memar_adaptor.fs.services.fs_copy')
differs = _m_fs_copy.copy
_m_fs_trash = import_module('bundles.memar_adaptor.fs.services.fs_trash')
soft_delete = _m_fs_trash.soft_delete
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
Host_Path = _m_fs_storage.Host_Path
URI_Path = _m_fs_storage.URI_Path
host_path_at = _m_fs_storage.host_path_at
Storage_Directory = _m_fs_storage.Storage_Directory
Storage_File = _m_fs_storage.Storage_File
import json
from collections.abc import Collection
from pathlib import Path
from machine.console import fail, note
EXTENSIONS_RELATIVE = URI_Path('.agents/vscode/extensions')
MANIFEST_NAME = 'package.json'

def editor_extensions_dir() -> Host_Path:
    """Where this platform's editor keeps the extensions it has installed."""
    return host_path_at(Host_Path(Path.home()), URI_Path('.vscode/extensions'))

def extension_folder_name(manifest: Host_Path) -> str:
    """The name the editor expects a folder to have, read from the manifest.

    <publisher>.<name>-<version> is the editor's own form and the marketplace's.
    A manifest without those fields names no installable extension, which is said
    rather than guessed around.
    """
    try:
        fields = json.loads(Storage_File(manifest).get_file_data().decode('utf-8'))
    except (OSError, ValueError) as error:
        fail(f'{manifest} cannot be read as an extension manifest ({error})')
    try:
        publisher = str(fields['publisher']).lower().replace('.', '')
        name = str(fields['name']).lower()
        version = str(fields['version'])
    except KeyError as missing:
        fail(f'{manifest} declares no {missing}, so it names no installable extension')
    return f'{publisher}.{name}-{version}'

def shipped_extensions(source_root: Host_Path) -> list[tuple[Host_Path, str]]:
    """Each extension folder under SOURCE_ROOT that has a manifest, with the folder name it installs under."""
    shipped: list[tuple[Host_Path, str]] = []
    for name in Storage_Directory(source_root).child_names():
        source = host_path_at(source_root, URI_Path(name))
        manifest = host_path_at(source, URI_Path(MANIFEST_NAME))
        if Storage_File(manifest).exists():
            shipped.append((source, extension_folder_name(manifest)))
    return shipped

def stale_extensions(checkout: Host_Path) -> list[Host_Path]:
    """Where an extension CHECKOUT ships is missing from the editor or differs from the checkout's.

    Empty when the checkout ships none or this machine has no editor, the two
    cases `install_extensions` skips; a folder that cannot be read counts as
    stale, since refreshing it is what would settle it.
    """
    source_root = host_path_at(checkout, EXTENSIONS_RELATIVE)
    installed = editor_extensions_dir()
    if not Storage_Directory(source_root).exists() or not Storage_Directory(installed).exists():
        return []
    stale: list[Host_Path] = []
    for source, name in shipped_extensions(source_root):
        target = host_path_at(installed, URI_Path(name))
        try:
            if not Storage_Directory(target).exists() or differs(source, target, NEVER_COPIED):
                stale.append(target)
        except OSError:
            stale.append(target)
    return stale

def install_extensions(checkout: Host_Path, only: Collection[Host_Path] | None=None, *, dry_run: bool=False) -> None:
    """Put the editor extensions this checkout ships into the editor; with ONLY, those landing there.

    With DRY_RUN it says what it would install or refresh and moves and writes nothing.

    The copy already there is the installer's own, so it is moved to the trash
    and the checkout's copy is written in its place: a change in the checkout
    that does not reach the editor is a change that is not installed, and a
    local edit in the old folder can be taken back from the trash. That is the
    whole of the reason, and the reason the step is repeated on every run
    instead of only on the first. ONLY is what `stale_extensions` returned, so
    a refresh moves nothing that is current.
    """
    source_root = host_path_at(checkout, EXTENSIONS_RELATIVE)
    if not Storage_Directory(source_root).exists():
        note(f'no editor extension to install: {source_root} is not there')
        return
    installed = editor_extensions_dir()
    if not Storage_Directory(installed).exists():
        note(f'no editor on this machine: {installed} is not there, so skipped')
        return
    for source, name in shipped_extensions(source_root):
        target = host_path_at(installed, URI_Path(name))
        if only is not None and target not in only:
            continue
        first_time = not Storage_Directory(target).exists()
        if dry_run:
            would = 'install' if first_time else 'refresh (the old folder to the trash)'
            note(f'dry-run: {would} {name} at {target}')
            continue
        if not first_time:
            soft_delete(target)
        _m_fs_copy.copy_tree(source, target, NEVER_COPIED)
        verb = 'installed' if first_time else 'refreshed'
        note(f'{name} {verb} at {target}')
        note(f'from {source}')
        note('reload the editor window to apply it')
