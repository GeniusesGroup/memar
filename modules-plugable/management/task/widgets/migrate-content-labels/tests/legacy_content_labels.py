#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from importlib import import_module
from pathlib import Path
TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
Label_Implement = import_module('modules-plugable.management.task.labels.acts.Implement').Label_Implement
_labels = import_module('modules-plugable.management.task.widgets.migrate-content-labels.legacy_content_labels')
labels_from_text = _labels.labels_from_text
Label_Research = import_module('modules-plugable.management.task.labels.Research').Label_Research


class LegacyContentLabels(unittest.TestCase):

    def test_decodes_identified_labels_without_an_act_specific_list(self) -> None:
        implement = Label_Implement.as_label
        source = f'---\nTitle: Plan\nLabels:\n  - {implement}\n---\n# Plan\n'
        self.assertEqual(labels_from_text(source), (implement,))

    def test_decodes_kind_value_fields_from_the_declared_label_graph(self) -> None:
        source = '---\nTitle: Plan\nAct: implement\nTopic: research\n---\n# Plan\n'
        labels = labels_from_text(source)
        self.assertEqual({label.id for label in labels}, {Label_Implement.id, Label_Research.id})

    def test_decodes_comma_separated_scalar_and_yaml_flow_values(self) -> None:
        source = '---\nTitle: Plan\nLabels: [implement, research]\n---\n# Plan\n'
        labels = labels_from_text(source)
        self.assertEqual({label.id for label in labels}, {Label_Implement.id, Label_Research.id})

    def test_decodes_comma_separated_legacy_labels_implement_and_draft(self) -> None:
        source = '---\nTitle: Plan\nLabels: implement, DRAFT\n---\n# Plan\n'
        labels = labels_from_text(source)
        self.assertEqual([label.title.casefold() for label in labels], ['implement', 'draft'])

    def test_refuses_unknown_values_in_a_comma_separated_legacy_field(self) -> None:
        source = '---\nTitle: Plan\nLabels: implement, unlisted-token\n---\n# Plan\n'
        with self.assertRaises(_labels.LabelProblem):
            labels_from_text(source)

    def test_does_not_guess_or_create_an_undeclared_label(self) -> None:
        source = '---\nTitle: Plan\nLabels:\n  - new-word\n---\n# Plan\n'
        with self.assertRaises(_labels.LabelProblem):
            labels_from_text(source)

    def test_rejects_a_well_formed_but_undeclared_label_identity(self) -> None:
        source = '---\nTitle: Plan\nLabels:\n  - Unlisted (99999999-9999-7999-8999-999999999999)\n---\n# Plan\n'
        with self.assertRaises(_labels.LabelProblem):
            labels_from_text(source)

    def test_content_without_legacy_label_fields_needs_no_conversion(self) -> None:
        self.assertEqual(labels_from_text('---\nTitle: Plan\n---\n# Plan\n'), ())


if __name__ == '__main__':
    unittest.main(verbosity=2)
