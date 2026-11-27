#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
REPO = next(p for p in TESTS.parents if p.name == 'bundles').parent
sys.path.insert(0, str(REPO / 'bundles' / 'memar'))
sys.path.insert(1, str(REPO))
sys.path.insert(2, str(REPO / 'bundles' / 'memar' / 'services'))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 20
location = import_module('bundles.memar.services.location.memar_location')

def make_repository(folder: Path) -> Path:
    (folder / 'docs').mkdir(parents=True)
    (folder / 'README.md').write_text('x\n', encoding='utf-8')
    skill = folder / '.agents' / 'skills' / 'memar'
    skill.mkdir(parents=True)
    (skill / 'SKILL.md').write_text('x\n', encoding='utf-8')
    return folder

class MemarRepository(unittest.TestCase):

    def test_the_working_folder_gives_the_enclosing_repository(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            repository = make_repository(Path(scratch) / 'project')
            inner = repository / 'a' / 'b'
            inner.mkdir(parents=True)
            with unittest.mock.patch.object(location, 'recorded_repo_value', return_value=''):
                self.assertEqual(location.memar_repository(inner), repository)

    def test_the_recorded_repository_wins_over_the_working_folder(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            recorded = make_repository(Path(scratch) / 'recorded')
            other = make_repository(Path(scratch) / 'other')
            with unittest.mock.patch.object(location, 'recorded_repo_value', return_value=str(recorded)):
                self.assertEqual(location.memar_repository(other), recorded)

    def test_a_folder_in_no_repository_is_refused_and_nothing_is_guessed(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            with unittest.mock.patch.object(location, 'recorded_repo_value', return_value=''):
                with self.assertRaises(SystemExit):
                    location.memar_repository(Path(scratch))

    def test_the_memar_repository_is_selected_from_explicit_working_directory(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            repository = make_repository(Path(scratch) / 'project')
            with unittest.mock.patch.object(location, 'recorded_repo_value', return_value=''):
                with unittest.mock.patch.object(location.Path, 'cwd', return_value=repository):
                    self.assertEqual(location.memar_repository(), repository)

class Program(unittest.TestCase):

    def setUp(self) -> None:
        self.before = location._PROGRAM

    def tearDown(self) -> None:
        location._PROGRAM = self.before

    def test_the_program_is_what_the_entry_declared(self) -> None:
        location.declare_program(('memar-binary',))
        self.assertEqual(location.program(), ('memar-binary',))

    def test_a_program_not_declared_is_refused_and_nothing_is_guessed(self) -> None:
        location._PROGRAM = None
        with self.assertRaises(SystemExit):
            location.program()

    def test_a_compiled_entry_is_its_own_executable(self) -> None:
        with unittest.mock.patch.object(sys, 'frozen', True, create=True), unittest.mock.patch.object(sys, 'executable', 'C:/x/memar.exe'):
            self.assertEqual(location.entry_program('ignored'), ('C:/x/memar.exe',))

    def test_a_source_entry_is_the_interpreter_and_the_absolute_script(self) -> None:
        with unittest.mock.patch.object(sys, 'executable', 'py'):
            command = location.entry_program(str(Path(__file__)))
        self.assertEqual(command, ('py', str(Path(__file__).resolve())))

if __name__ == '__main__':
    unittest.main()
