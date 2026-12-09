#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests that each shared service fact has one home, across `bundles/memar`.

    python bundles/memar/tests/shared_types.py

The subject is the rule [A Fact in Code Is Written Once](../../../../modules-plugable/knowledge/documentation/documentation/documentation.md#a-fact-in-code-is-written-once)
applied to a few facts the memar shelf still shares across scripts: a task id,
a project's name and its path, a claim, and plan dependency keys. Each is
declared as a type in a file of its own. This suite is a stopgap scan of
sources; a module's own facts (including Priority) are tested in that
module's tests/, not here. Named for the concern per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md),
in the `tests/` folder of the shelf that owns it per
[Test Placement](../../../../modules/process/test/rules/test-placement/test-placement.md).

Nothing here writes.

What is pinned, and what each pin is for:

  OneHome   For each fact a pattern that would spell it, and the one file
            allowed to: the form and clock format of a task id, the names
            and life of a claim, the two project flags and their attributes,
            the front-matter keys read as strings, and the dependency key
            and its inverse.

Usage is the interface. Do not duplicate these recipes as prose catalogs.
"""
from __future__ import annotations
import re
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = TESTS.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
SHELVES = ('machine',)
TOP = SCRIPTS.parent.parent
SERVICES = SCRIPTS / 'services'

def sources() -> dict[str, str]:
    found: dict[str, str] = {}
    for shelf in SHELVES:
        for path in sorted((SERVICES / shelf).glob('*.py')):
            found[f'services/{shelf}/{path.name}'] = path.read_bytes().decode('utf-8')
    for top in ('modules', 'modules-plugable', 'bundles/memar'):
        for path in sorted((TOP / top).rglob('*.py')):
            relative = path.relative_to(TOP)
            if 'tests' not in relative.parts and '__pycache__' not in relative.parts:
                found[relative.as_posix()] = path.read_bytes().decode('utf-8')
    found['memar'] = (SCRIPTS.parent / 'memar_adaptor' / 'cli' / 'memar').read_bytes().decode('utf-8')
    return found
SPELLINGS = (('the form of a task id', '\\\\d\\{8\\}-T', 'modules-plugable/management/task/primitive/task_id.py'), ('the clock format of a task id', '%Y%m%d-T', 'modules-plugable/management/task/primitive/task_id.py'), ("a claim's file name as a name", '\\bCLAIM_(?:NAME|TAKEOVER_NAME|STALE_SECONDS)\\b', 'modules-plugable/management/task/primitive/claim.py'), ("a claim's takeover guard", 'claim\\.takeover', 'modules-plugable/management/task/primitive/claim.py'), ("the flag that carries a project's name", '[\\"\']--project[\\"\']', 'modules/computer/software/primitive/project_name.py'), ("the flag that carries a project's path", '[\\"\']--project-path[\\"\']', 'modules/computer/software/primitive/project_path.py'), ('the old flag names', '\\b(?:NAME|PATH)_FLAG\\b', 'services/none.py'), ('the attribute a parser gives the path flag', 'getattr\\(args, [\\"\']project_path[\\"\']', 'services/none.py'), ("a plan's key read as a string", '\\.get\\(\\"(?:title|project|parent|conversation|opened|topic|kind|task)\\"', 'services/none.py'), ("the key of a plan's dependencies, as a string literal", '[\\"\']depends_on[\\"\']', 'modules-plugable/knowledge/documentation/plan/primitive/plan_key.py'), ("the written key of a plan's dependencies", '[\\"\']Depends_on[\\"\']', 'services/none.py'), ("the inverse of a plan's dependencies", '[\\"\']Depends_for[\\"\']', 'modules-plugable/management/task/services/dependency.py'), ("a plan's topic helper by its old name", '\\b(?:normalized_topic|checked_topic|topic_of|new_task_id|is_task_id)\\b', 'services/none.py'))

class OneHome(unittest.TestCase):

    def test_each_fact_is_spelled_only_in_its_home(self) -> None:
        files = sources()
        for fact, pattern, home in SPELLINGS:
            with self.subTest(fact=fact):
                regex = re.compile(pattern)
                outside = sorted((name for name, text in files.items() if name != home and regex.search(text)))
                self.assertEqual(outside, [], f'{fact} is spelled outside {home}')

    def test_the_homes_exist_and_spell_what_they_own(self) -> None:
        files = sources()
        for fact, pattern, home in SPELLINGS:
            if home.endswith('none.py'):
                continue
            with self.subTest(fact=fact):
                self.assertIn(home, files)
if __name__ == '__main__':
    unittest.main(verbosity=2)
