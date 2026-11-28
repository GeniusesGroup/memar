#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import importlib.util
from pathlib import Path
from bundles.memar_adaptor.fs.services.storage import Host_Path
from typing import Callable


DEFAULT_BATCH = 100
LEGACY_DECODER_MODULE = "modules-plugable.management.task.widgets.migrate-content-labels.legacy_content_labels"
MIGRATOR_MODULE = "modules-plugable.management.task.widgets.migrate-content-labels.migrate_content_labels"
STATE_MODULE = "modules-plugable.management.task.widgets.migrate-content-labels.migration_state"
WORKER_MODULE = "bundles.memar.services.update.widgets.release-migration.migration_worker"
GATE_MODULE = "bundles.memar.services.update.widgets.release-migration.release_migration"
TRANSITIONAL_MODULES = frozenset((LEGACY_DECODER_MODULE, MIGRATOR_MODULE, WORKER_MODULE))
MIGRATION_VERSION = __import__(STATE_MODULE, fromlist=["MIGRATION_VERSION"]).MIGRATION_VERSION


class PartialMigrationRuntime(ValueError):
    """A candidate keeps only some of the transitional migration runtime."""


def migration_runtime_mode(release_modules) -> str:
    """Classify a candidate as transitional or retired, refusing partial runtimes."""
    modules = set(release_modules)
    if STATE_MODULE not in modules or GATE_MODULE not in modules:
        raise PartialMigrationRuntime("release must retain the migration checkpoint and retirement gate modules")
    held = modules & TRANSITIONAL_MODULES
    if not held:
        return "retired"
    if held == TRANSITIONAL_MODULES:
        return "transitional"
    missing = ", ".join(sorted(TRANSITIONAL_MODULES - held))
    raise PartialMigrationRuntime(f"release has an incomplete migration runtime; missing {missing}")


def retirement_required(release_modules) -> bool:
    """Whether a fully classified candidate has retired every migration worker path."""
    return migration_runtime_mode(release_modules) == "retired"


def migration_worker_available() -> bool:
    """Whether this active artifact includes the isolated worker module."""
    return importlib.util.find_spec(WORKER_MODULE) is not None


def schedule(root: Host_Path | None = None, *, release: str | None = None, batch: int = DEFAULT_BATCH,
             project_folders: Callable[[], tuple[Host_Path, ...]] | None = None,
             launch: Callable[..., object] | None = None) -> int:
    """Schedule migration only in artifacts that retain the complete worker runtime."""
    if not migration_worker_available():
        return 0
    worker = __import__(WORKER_MODULE, fromlist=["schedule"])
    return worker.schedule(root=root, release=release, batch=batch,
                           project_folders=project_folders, launch=launch)


def can_retire_legacy_read(migration: str, *, projects: Callable[[], tuple[Path, ...]] | None = None) -> bool:
    """Check durable accepted checkpoints without importing the retired migrator or decoder."""
    if projects is None:
        projects = __import__("modules.computer.software.services.project_list",
                              fromlist=["project_folders"]).project_folders
    state_module = __import__(STATE_MODULE, fromlist=["MigrationStateStore"])
    memory = __import__("bundles.memar.services.memory.memory", fromlist=["open_graph"])
    record = __import__("modules-plugable.computer.memory.record.record", fromlist=["Needs"])
    for project in projects():
        try:
            graph = memory.open_graph(Path(project), record.Needs())
            if hasattr(graph, "reason") and hasattr(graph, "detail"):
                return False
            state_store = state_module.MigrationStateStore(graph)
            state = state_store.read()
            if state_store.fingerprint() != state["graph_state"]:
                return False
        except Exception:
            return False
        if (not state["accepted"] or not state["verified"] or state["phase"] != "complete"
                or state["version"] != migration):
            return False
    return True


class Release_Migration:
    """The release widget that starts available workers and enforces decoder retirement."""

    def Schedule(self, release: str | None=None, batch: int=DEFAULT_BATCH) -> int:
        return schedule(release=release, batch=batch)

    def Can_Retire_Legacy_Read(self, migration: str) -> bool:
        return can_retire_legacy_read(migration)
