#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
from importlib import import_module
from urllib.parse import quote
from bundles.memar_adaptor.fs.services.storage import Host_Path
from bundles.memar.services.update.release_types import FileURI


@dataclass(frozen=True)
class Assessment:
    has_installed_release: bool
    installed_release_is_current: bool
    newer_source_file_uri: FileURI | None


def why(source: Host_Path, root: Host_Path) -> Assessment:
    """Return installation state separately from the identity of a newer source file."""
    release = import_module('bundles.memar.targets.python.release')
    errors = import_module('bundles.memar.services.update.errors.errors')
    try:
        release.current(root)
    except errors.NoneInstalled:
        return Assessment(False, False, None)
    newer_source = release.newer_source_file(source, root)
    if newer_source is None:
        return Assessment(True, True, None)
    path = Host_Path(newer_source).resolve()
    path_from_source = path.relative_to(source.resolve())
    encoded = '/'.join(quote(part, safe='-._~') for part in path_from_source.parts)
    return Assessment(True, False, FileURI(f'fs://memar-source/{encoded}'))
