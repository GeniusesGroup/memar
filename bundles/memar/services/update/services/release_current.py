#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path
from bundles.memar.services.update.release_types import ReleaseIdentifier


def current(root: Host_Path) -> ReleaseIdentifier:
    """Read and validate MEMAR_APP/current."""
    release = import_module('bundles.memar.targets.python.release')
    return ReleaseIdentifier(release.current(root))
