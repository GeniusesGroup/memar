#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path
from bundles.memar.services.update.release_types import ReleaseIdentifier


def activate(root: Host_Path, identifier: ReleaseIdentifier) -> ReleaseIdentifier:
    """Atomically make an existing verified release under MEMAR_APP current."""
    release = import_module('bundles.memar.targets.python.release')
    name = str(identifier)
    release.point(root, name)
    release.prune_releases(root)
    return ReleaseIdentifier(release.current(root))
