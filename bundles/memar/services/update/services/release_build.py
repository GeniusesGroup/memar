#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from bundles.memar.services.update.release_types import ReleaseIdentifier


def build(source: Path, root: Path) -> ReleaseIdentifier:
    """Build and verify one release beneath MEMAR_APP without activating it."""
    release = import_module('bundles.memar.targets.python.release')
    made = release.build(Path(source), release.releases_of(Path(root)))
    return ReleaseIdentifier(made.name)
