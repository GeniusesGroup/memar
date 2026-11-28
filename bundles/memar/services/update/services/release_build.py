#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path
from bundles.memar.services.update.release_types import ReleaseIdentifier


def build(source: Host_Path, root: Host_Path) -> ReleaseIdentifier:
    """Build and verify one release beneath MEMAR_APP without activating it."""
    release = import_module('bundles.memar.targets.python.release')
    made = release.build(source, release.releases_of(root))
    return ReleaseIdentifier(made.name)
