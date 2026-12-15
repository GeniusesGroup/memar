#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import sys
import unittest
from unittest import mock
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

TOP = next(path for path in Path(__file__).resolve().parents
           if (path / "modules-plugable").is_dir() and (path / "bundles").is_dir())
sys.path[:0] = [str(TOP / "bundles" / "memar" / "services"), str(TOP / "bundles" / "memar"), str(TOP)]
sys.dont_write_bytecode = True
BUDGET_SECONDS = 10

_decoder = import_module("modules-plugable.management.task.widgets.migrate-content-labels.legacy_content_labels")


class TimelineProjectRead(unittest.TestCase):

    def test_read_contents_uses_the_named_project_records_branch(self):
        timeline = import_module("modules.management.timeline.services.timeline_files")
        task_store = import_module("bundles.memar_adaptor.git.services.task_store")
        project = Path("foreign-project")
        with mock.patch.object(task_store, "on_branch", return_value=True) as on_branch, \
             mock.patch.object(task_store, "tree", return_value={
                 "content.00001.md": b"---\nkind: note\ncontent: 11111111-1111-7111-8111-111111111111\n---\nbody\n"
             }) as tree:
            contents = timeline.read_contents(Path("task-id"), project=project)
        self.assertEqual(on_branch.call_count, 2)
        self.assertEqual(tree.call_count, 2)
        on_branch.assert_has_calls([mock.call("task-id", project)] * 2)
        tree.assert_has_calls([mock.call("task-id", project)] * 2)
        self.assertEqual([(part.number, part.header["kind"], part.body) for part in contents], [(1, "note", "body\n")])


class CleanLegacyText(unittest.TestCase):

    def test_removes_all_legacy_label_front_matter_and_preserves_other_text(self):
        source = (
            "---\nTitle: Work\nLabels:\n  - implement\nTopic: research\n"
            "Act: implement\nKind: design\nProject: /work\n---\n# Work\n\nBody\n"
        )
        self.assertEqual(
            _decoder.clean_legacy_fields(source),
            "---\nTitle: Work\nProject: /work\n---\n# Work\n\nBody\n",
        )

    def test_content_without_a_front_matter_label_is_unchanged(self):
        source = "---\nTitle: Work\nProject: /work\n---\n# Work\n"
        self.assertEqual(_decoder.clean_legacy_fields(source), source)


class MigrationLabelPolicy(unittest.TestCase):

    def test_content_policy_uses_the_registered_label_widget_before_pending_content(self):
        widget = import_module(
            "modules-plugable.management.task.widgets.migrate-content-labels.migrate_content_labels"
        )
        policy = import_module(
            "modules-plugable.knowledge.label.widgets.ensure-allowed-label-kinds.ensure_allowed_label_kinds"
        )
        events = []

        class Registry:
            def get_by_id(self, identifier):
                return policy_service if identifier == policy.SERVICE_IDENTIFIER else None

        class PolicyService:
            def Invoke(self, request):
                events.append(("policy", request.GetSubjectIdentifier(), request.GetProjectPath()))
                return policy.Ensure_Allowed_Label_Kinds_Response(), None

        class Base:
            timeline = "task-id"
            pending = {}
            refs = ()

        policy_service = PolicyService()
        content_type = SimpleNamespace(
            CONTENT_TYPE_IDENTIFIER="20261126-T170000.812693089Z-BE809260FC143028",
            classify=lambda identifier, *, graph_runtime: events.append(("type", identifier)),
        )
        timeline = widget.MigrationTimeline(
            Base(), "11111111-1111-7111-8111-111111111111", Registry(),
            Path("project"), content_type,
        )
        content = timeline.add_content("plan", "clean text\n")

        self.assertEqual([event[0] for event in events], ["type", "policy"])
        self.assertEqual(events[0], ("type", content))
        self.assertEqual(events[1], ("policy", content_type.CONTENT_TYPE_IDENTIFIER, Path("project")))
        self.assertEqual(timeline.pending[content], ("plan", "clean text\n"))


if __name__ == "__main__":
    unittest.main()
