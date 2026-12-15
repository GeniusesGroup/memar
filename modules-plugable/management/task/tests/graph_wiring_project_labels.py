#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.identity.identifier.spelling import parse, text
TIER = 'unit'
BUDGET_SECONDS = 120
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP / 'bundles' / 'memar' / 'services'))
sys.path.insert(1, str(TOP / 'bundles' / 'memar'))
sys.path.insert(2, str(TOP))
sys.dont_write_bytecode = True
_m_volatile = import_module('modules.computer.memory.volatile.volatile')
_m_graph = import_module('modules-plugable.math.graph.graph')
_m_services = import_module('modules.process.service.primitive.registry')
wiring = import_module('modules-plugable.knowledge.label.services.graph-wiring.graph_wiring')
faces = import_module('modules-plugable.knowledge.label.services.register_services')
ATTACH = import_module('modules-plugable.knowledge.label.services.attach-label-service.attach_label_service').SERVICE_IDENTIFIER
READ = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service').SERVICE_IDENTIFIER
THING_TEXT = '19730727-T025950.684291072Z-80000000000000E1'
PROJECT_LABEL_ID = '20240610-T023518.400000000Z-80000000000000C1'
DESIGN_ID = '20261017-T131924.465000981Z-8EEB6E37DDCE016D'
MEMAR_TASKS_ID = '20261017-T133528.204001940Z-96E138952AAB81F5'
DECLARATION = '''from modules.knowledge.label.primitive.declared_label import DeclaredLabel

class Label_ProjectOnly(DeclaredLabel):
    title = 'project-only'
    id = '%s'
    labels = ()
''' % PROJECT_LABEL_ID


class RoundTrip(unittest.TestCase):

    def setUp(self) -> None:
        self.graph = _m_graph.Graph_Store(_m_volatile.Volatile(), _m_graph.LAYOUT_COMPACT)
        self.opener = wiring.wired_opener()
        self.opener.open_graph_fn = lambda project, needs: self.graph
        self.services = _m_services.Registry()
        faces.register_services(self.services, lambda: self.opener)

    def call(self, service_id, **arguments):
        return self.services.get_by_id(service_id).Invoke(**arguments)

    def ids_read(self, project) -> list[str]:
        text = self.call(READ, thing=THING_TEXT, project=project)
        return sorted(text(parse(part)) for part in text.replace('(', ' ').replace(')', ' ').split() if len(part) == 36)

    def test_a_label_declared_in_a_project_labels_folder_round_trips(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            (project / 'labels').mkdir()
            (project / 'labels' / 'ProjectOnly.py').write_text(DECLARATION, encoding='utf-8')
            self.call(ATTACH, thing=THING_TEXT, word=f'project-only({PROJECT_LABEL_ID})', project=project)
            self.assertEqual(self.ids_read(project), [PROJECT_LABEL_ID])
            self.assertEqual(self.opener.title_of_project(project)(PROJECT_LABEL_ID), 'project-only')

    def test_the_real_design_and_memar_tasks_labels_round_trip(self) -> None:
        self.call(ATTACH, thing=THING_TEXT, word=f'design({DESIGN_ID})', project=TOP)
        self.call(ATTACH, thing=THING_TEXT, word=f'memar-tasks({MEMAR_TASKS_ID})', project=TOP)
        self.assertEqual(self.ids_read(TOP), sorted([DESIGN_ID, MEMAR_TASKS_ID]))

    def test_one_title_per_id_even_when_the_scan_loads_a_second_class(self) -> None:
        titles = wiring.project_titles(TOP)
        self.assertEqual(titles(DESIGN_ID), 'design')
        self.assertEqual(titles(MEMAR_TASKS_ID), 'memar-tasks')


if __name__ == '__main__':
    unittest.main()
