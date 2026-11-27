#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path


def write(root: Path, source: Path | None=None) -> None:
    """Write stable launchers into the application root, binding the source checkout explicitly."""
    release = import_module('bundles.memar.targets.python.release')
    release.write_shims(Path(root), source)
