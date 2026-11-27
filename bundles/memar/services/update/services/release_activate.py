#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
from bundles.memar.services.update.release_types import ReleaseIdentifier


def activate(root: Path, identifier: ReleaseIdentifier) -> ReleaseIdentifier:
    """Atomically make an existing verified release under MEMAR_APP current."""
    release = import_module('bundles.memar.targets.python.release')
    name = str(identifier)
    release.point(Path(root), name)
    release.prune_releases(Path(root))
    return ReleaseIdentifier(release.current(Path(root)))
