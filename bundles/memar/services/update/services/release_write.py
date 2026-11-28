#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path


def write(root: Host_Path, source: Host_Path | None=None) -> None:
    """Write stable launchers into the application root, binding the source checkout explicitly."""
    release = import_module('bundles.memar.targets.python.release')
    release.write_shims(root, source)
