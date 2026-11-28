#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, host_path_at
from bundles.memar.services.update.release_types import ReleaseIdentifier


def install(source: Host_Path, root: Host_Path) -> ReleaseIdentifier:
    """Build, write launchers, and activate a verified release as one installation operation."""
    modules = import_module('modules.computer.software.edges.manifest.services.bundle_modules').modules_of(
        host_path_at(source, URI_Path('bundles/memar'))
    )
    migration = import_module('bundles.memar.services.update.widgets.release-migration.release_migration')
    try:
        retirement = migration.retirement_required(modules)
    except migration.PartialMigrationRuntime as problem:
        errors = import_module('bundles.memar.services.update.errors.errors')
        raise errors.ReleaseRefused(f'the release has an incomplete migration runtime: {problem}') from None
    if retirement and not migration.can_retire_legacy_read(migration.MIGRATION_VERSION):
        errors = import_module('bundles.memar.services.update.errors.errors')
        raise errors.ReleaseRefused(
            'the release retires the migration worker and decoder, but not every registered project has a current, verified and accepted migration checkpoint'
        )
    release = import_module('bundles.memar.targets.python.release')
    build = import_module('bundles.memar.services.update.services.release_build')
    write = import_module('bundles.memar.services.update.services.release_write')
    activate = import_module('bundles.memar.services.update.services.release_activate')
    with release.locked(root):
        identifier = build.build(source, root)
        write.write(root, source)
        return activate.activate(root, identifier)
