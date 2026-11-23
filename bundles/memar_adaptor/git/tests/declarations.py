#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from importlib import import_module
from pathlib import Path
import sys
import argparse
import unittest
from unittest.mock import patch

TOP = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(TOP), str(TOP / 'bundles/memar/services')]
sys.dont_write_bytecode = True
BUDGET_SECONDS = 20

class WorkingDeclarations(unittest.TestCase):
    def test_commit_prepared_file_spelling_keeps_a_comma_inside_the_file_name(self):
        module = import_module('bundles.memar_adaptor.git.services.commit')
        parser = argparse.ArgumentParser()
        run = module.describe(parser.add_subparsers())
        parsed = parser.parse_args(['commit', '--repository', '.', '-F', 'message', '--as', 'a=part,one', '--no-task'])
        with patch.object(module, 'cmd_commit') as command:
            run(parsed)
        self.assertEqual(command.call_args.args[2], ['a=part,one'])

    def test_working_verbs_take_plain_values_and_keep_the_required_repository(self):
        for verb, words, flags in (
            ('remove', ((Path('a'),),), {}),
            ('restore', ((Path('a'),),), {'confirm': 'DISCARD-UNCOMMITTED'}),
            ('rename', (Path('a'), Path('b')), {}),
        ):
            with self.subTest(verb=verb):
                module = import_module('bundles.memar_adaptor.git.services.' + verb)
                declaration, = module.DECLARATIONS
                self.assertEqual(declaration.name, verb)
                repository = next(f for f in declaration.fields if f.name == 'repository')
                self.assertEqual((repository.kind, repository.shape, repository.required), ('path', 'flag', True))
                with patch.object(module, 'cmd_' + verb) as command:
                    declaration.function(*words, repository=Path('/repo'), **flags)
                    expected = [Path('/repo'), *words]
                    if verb == 'restore':
                        expected.append('DISCARD-UNCOMMITTED')
                    command.assert_called_once_with(*expected)

    def test_domain_refusals_keep_the_command_error_message(self):
        module = import_module('bundles.memar_adaptor.git.services.remove')
        error = import_module('bundles.memar_adaptor.git.errors.errors').PathAbsent
        with patch.object(module, 'cmd_remove', side_effect=error('absent')), \
             self.assertRaisesRegex(SystemExit, '^error: absent$'):
            module.DECLARATIONS[0].function((Path('a'),), repository=Path('/repo'))

if __name__ == '__main__':
    unittest.main()
