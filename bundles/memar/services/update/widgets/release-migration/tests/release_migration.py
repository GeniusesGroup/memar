#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from unittest.mock import Mock, patch

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path[:0] = [str(TOP / 'bundles' / 'memar' / 'services'), str(TOP / 'bundles' / 'memar'), str(TOP)]
BUDGET_SECONDS = 10
migration = import_module("bundles.memar.services.update.widgets.release-migration.release_migration")
suite_scratch = import_module('modules.process.test.services.test_scratch').suite_scratch


class RetirementGate(unittest.TestCase):

    def test_candidate_runtime_must_be_complete_or_fully_retired(self):
        transitional = {*migration.TRANSITIONAL_MODULES, migration.STATE_MODULE, migration.GATE_MODULE}
        retired = {migration.STATE_MODULE, migration.GATE_MODULE, "ordinary.reader"}
        self.assertEqual(migration.migration_runtime_mode(transitional), "transitional")
        self.assertFalse(migration.retirement_required(transitional))
        self.assertEqual(migration.migration_runtime_mode(retired), "retired")
        self.assertTrue(migration.retirement_required(retired))
        for partial in (
            retired | {migration.LEGACY_DECODER_MODULE},
            retired | {migration.MIGRATOR_MODULE},
            retired | {migration.WORKER_MODULE},
            transitional - {migration.LEGACY_DECODER_MODULE},
        ):
            with self.subTest(partial=partial), self.assertRaises(migration.PartialMigrationRuntime):
                migration.migration_runtime_mode(partial)

    def test_retired_artifact_imports_keep_gate_and_state_but_drop_worker_modules(self):
        release = import_module("bundles.memar.targets.python.release")
        retired = {migration.STATE_MODULE, migration.GATE_MODULE}
        imports = set(migration.TRANSITIONAL_MODULES) | retired
        retained = set(release.imports_for_release(imports, retired))
        self.assertEqual(retained, retired)
        self.assertNotIn("migration-worker", release.verification_roles_for_release(False))

    def test_every_project_checkpoint_and_graph_fingerprint_must_match(self):
        state_module = import_module(migration.STATE_MODULE)
        memory = import_module("bundles.memar.services.memory.memory")
        projects = (Path("project-one"), Path("project-two"))
        states = {
            project: {
                "accepted": True, "verified": True, "phase": "complete",
                "version": migration.MIGRATION_VERSION, "graph_state": "fingerprint",
            }
            for project in projects
        }

        class Store:
            def __init__(self, graph):
                self.project = graph

            def read(self):
                return states[self.project]

            def fingerprint(self):
                return "fingerprint"

        with patch.object(memory, "open_graph", side_effect=lambda project, needs: project), \
             patch.object(state_module, "MigrationStateStore", Store):
            self.assertTrue(migration.can_retire_legacy_read(
                migration.MIGRATION_VERSION, projects=lambda: projects,
            ))
            states[projects[1]] = {**states[projects[1]], "accepted": False}
            self.assertFalse(migration.can_retire_legacy_read(
                migration.MIGRATION_VERSION, projects=lambda: projects,
            ))
            states[projects[1]] = {**states[projects[1]], "accepted": True, "graph_state": "old-fingerprint"}
            self.assertFalse(migration.can_retire_legacy_read(
                migration.MIGRATION_VERSION, projects=lambda: projects,
            ))

    def test_release_install_refuses_partial_runtime_before_build_or_acceptance(self):
        install = import_module("bundles.memar.services.update.services.release_install")
        modules = import_module("modules.computer.software.edges.manifest.services.bundle_modules")
        errors = import_module("bundles.memar.services.update.errors.errors")
        candidate = {migration.STATE_MODULE, migration.GATE_MODULE, migration.MIGRATOR_MODULE}
        with patch.object(modules, "modules_of", return_value=candidate), \
             patch.object(migration, "can_retire_legacy_read") as accept:
            with self.assertRaises(errors.ReleaseRefused):
                install.install(Path("release-source"), Path("installed-root"))
        accept.assert_not_called()

    def test_release_install_gates_a_fully_retired_runtime(self):
        install = import_module("bundles.memar.services.update.services.release_install")
        modules = import_module("modules.computer.software.edges.manifest.services.bundle_modules")
        errors = import_module("bundles.memar.services.update.errors.errors")
        candidate = {migration.STATE_MODULE, migration.GATE_MODULE, "ordinary.reader"}
        with patch.object(modules, "modules_of", return_value=candidate), \
             patch.object(migration, "can_retire_legacy_read", return_value=False) as accept:
            with self.assertRaises(errors.ReleaseRefused):
                install.install(Path("release-source"), Path("installed-root"))
        accept.assert_called_once_with(migration.MIGRATION_VERSION)


class WorkerRole(unittest.TestCase):

    def test_worker_command_targets_the_active_single_artifact(self):
        worker = import_module("bundles.memar.services.update.widgets.release-migration.migration_worker")
        import os
        with tempfile.TemporaryDirectory(dir=suite_scratch()) as scratch:
            root = Path(scratch)
            executable = root / "bin" / "release" / ("Memar.exe" if os.name == "nt" else "Memar")
            executable.parent.mkdir(parents=True, exist_ok=True)
            executable.touch()
            command = worker.worker_command(root, "release", Path("project"), 12)
            self.assertEqual(Path(command[0]), executable)
            self.assertEqual(command[1:], ("--migration-worker", str(Path("project").resolve()), "12"))


class Schedule(unittest.TestCase):

    def test_enumerates_projects_structurally_and_starts_one_isolated_worker_per_project(self):
        worker = import_module("bundles.memar.services.update.widgets.release-migration.migration_worker")
        projects = (Path("project-one"), Path("project-two"))
        listed = Mock(return_value=projects)
        launch = Mock()
        started = worker.schedule_workers(
            root=Path("installed-root"), release="20261127T000000Z", batch=25,
            project_folders=listed, launch=launch,
        )
        self.assertEqual(started, 2)
        listed.assert_called_once_with()
        self.assertEqual([call.kwargs["project"] for call in launch.call_args_list], list(projects))
        self.assertTrue(all(call.kwargs["isolated"] for call in launch.call_args_list))
        self.assertEqual([call.kwargs["batch"] for call in launch.call_args_list], [25, 25])

    def test_retired_release_schedule_is_a_no_op(self):
        with patch.object(migration, "migration_worker_available", return_value=False):
            self.assertEqual(migration.Release_Migration().Schedule(), 0)

    def test_default_worker_root_uses_installed_application_root(self):
        worker = import_module("bundles.memar.services.update.widgets.release-migration.migration_worker")
        env_location = import_module("machine.env_location")
        application = Path("installed-memar")
        launch = Mock()
        listed = lambda: (Path("project"),)
        with patch.object(env_location, "resolve_memar_app", return_value=application), \
             patch.object(worker, "_active_release", return_value="active"), \
             patch.object(worker, "schedule_workers", return_value=1) as schedule_workers:
            self.assertEqual(worker.schedule(
                project_folders=listed, launch=launch,
            ), 1)
        schedule_workers.assert_called_once()
        self.assertEqual(schedule_workers.call_args.kwargs["root"], application.resolve())
        self.assertEqual(schedule_workers.call_args.kwargs["release"], "active")
        self.assertEqual(schedule_workers.call_args.kwargs["batch"], worker.DEFAULT_BATCH)
        self.assertIs(schedule_workers.call_args.kwargs["project_folders"], listed)
        self.assertIs(schedule_workers.call_args.kwargs["launch"], launch)

    def test_returns_without_waiting_for_worker_completion(self):
        worker = import_module("bundles.memar.services.update.widgets.release-migration.migration_worker")
        launch = Mock(return_value=object())
        self.assertEqual(worker.schedule_workers(
            root=Path("installed-root"), release="active", batch=10,
            project_folders=lambda: (Path("project"),), launch=launch,
        ), 1)
        launch.assert_called_once()


if __name__ == "__main__":
    unittest.main()
