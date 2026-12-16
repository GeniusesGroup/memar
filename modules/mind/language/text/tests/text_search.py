#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 20
import io
import sys
from pathlib import Path
TOP = next(parent for parent in Path(__file__).resolve().parents if (parent / 'modules-plugable').is_dir())
sys.path[:0] = [str(TOP), str(TOP / 'bundles' / 'memar'), str(TOP / 'bundles' / 'memar' / 'services')]
import argparse
from importlib import import_module
import tempfile
import unittest
import unittest.mock

search = import_module('modules.mind.language.text.services.text_search')
find = import_module('modules.mind.language.text.services.text_find')
reference = import_module('modules.knowledge.content.services.reference')
project_find = import_module('modules.computer.software.services.project_find')

class RequestStreams(unittest.TestCase):

    def test_content_matches_are_written_to_the_request_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / 'source.md'
            source.write_text('needle here\n', encoding='utf-8')
            out, err = io.StringIO(), io.StringIO()
            context = type('Context', (), {'stdout': out, 'stderr': err})()
            args = argparse.Namespace(patterns=['needle'], sources=[] , context=context)
            with unittest.mock.patch.object(project_find, 'project_from_args', return_value=root), \
                    unittest.mock.patch.object(search, 'content_files', return_value=[source]):
                search.run(args)
            self.assertEqual(out.getvalue(), 'source.md:1:needle here\n')
            self.assertEqual(err.getvalue(), '')

    def test_ranked_content_results_and_notes_use_request_streams(self) -> None:
        root = Path('request-root')
        out, err = io.StringIO(), io.StringIO()
        context = type('Context', (), {'stdout': out, 'stderr': err})()
        args = argparse.Namespace(text='topic', top=5, links=True, sources=[], context=context)
        with unittest.mock.patch.object(project_find, 'project_from_args', return_value=root), \
                unittest.mock.patch.object(find, 'find_output', return_value=(['summary', 'ranked line'], ('read note',))):
            find.run(args)
        self.assertEqual(out.getvalue(), 'summary\nranked line\n')
        self.assertEqual(err.getvalue(), 'read note\n')

    def test_content_root_uses_request_working_folder_and_environment(self) -> None:
        working = Path('request-root')
        environment = {'MEMAR_REPO': 'request-checkout'}
        with unittest.mock.patch.object(reference._m_memar_location, 'memar_repository', return_value=Path('request-checkout')) as repository:
            self.assertEqual(reference.content_root(working=working, environ=environment), Path('request-checkout'))
        repository.assert_called_once_with(working, environ=environment)

if __name__ == '__main__':
    unittest.main(verbosity=2)
