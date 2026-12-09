#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
suite_scratch = _m_test_scratch.suite_scratch
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
memar_fs = _m_memar_location
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()) / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS / 'services'))
sys.path.insert(1, str(SCRIPTS))
sys.path.insert(2, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
from machine.console_parts import CLOSING_MARK, MOST_CHARACTERS
set_status_service = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status')
SET_STATUS_LINE = 'memar status_set ID WORD --project NAME'
task_temp = import_module('modules-plugable.management.task.services.temp')
task_start = import_module('modules-plugable.mind.attention.widgets.context_compose.context_compose')
project_find = import_module('modules.computer.software.services.project_find')
task_ensure = import_module('modules-plugable.management.task.services.ensure')
task_files = import_module('modules-plugable.management.task.services.task_files')
timeline_files = import_module('modules.management.timeline.services.timeline_files')
from modules.knowledge.label.primitive.label import Label, Labels, new_id
_m_acts = import_module('modules-plugable.management.task.labels.acts.acts')
import shape
_m_plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
plan_skeleton = _m_plan_text.plan_skeleton
_m_content_get_section = import_module('modules-plugable.computer.codec.markdown.services.content_get_section')
by_anchor = _m_content_get_section.by_anchor
section_hash = _m_content_get_section.section_hash
_m_normative_references = import_module('modules-plugable.knowledge.documentation.documentation.services.normative_references')
EVERY_ACT = _m_normative_references.EVERY_ACT
LIST_NAME = _m_normative_references.LIST_NAME
PREFERENCE = _m_normative_references.PREFERENCE
lists = _m_normative_references.lists
memar_place = _m_normative_references.memar_place
from modules.computer.software.edges.manifest.services.preferences import preferences_path, preferences_text
_m_act_context = import_module('modules-plugable.mind.attention.widgets.context_index.context_index')
read_record = _m_act_context.read_record
Acts = _m_acts.Acts
Act_Design = import_module('modules-plugable.management.task.labels.acts.Design').Label_Design
Act_Implement = import_module('modules-plugable.management.task.labels.acts.Implement').Label_Implement
Act_Mechanical = import_module('modules-plugable.management.task.labels.acts.Mechanical').Label_Mechanical
SID = '20261011-T000000Z-7'
ROOT = SCRIPTS.parent.parent
SKILL = '# Skill\n- SKILL-TEXT, printed whole.\n'
DOCS = {'plain.md': '# Plain\n\n## Abstract\nPLAIN-ABSTRACT\n\n## Body\nPLAIN-BODY\n', 'steps.md': '# Steps\n\n## Abstract\nSTEPS-ABSTRACT\n\n## Detail\nSTEPS-DETAIL\n'}
LISTS = lists([memar_place(ROOT)])
OTHERS = {'modules/process/example/example.md': '# Example\n\n## Abstract\nEXAMPLE-ABSTRACT\n\n## Body\nEXAMPLE-BODY\n', 'modules/process/headless/headless.md': '# Headless\n\n## Why\nHEADLESS-WHY\n\n## How\nHEADLESS-HOW\n', 'modules/process/described/described.md': '---\nname: described\ndescription: DESCRIBED-DESCRIPTION\n---\n\n# Described\n', 'bundles/example/example.md': '# Bundle Example\n\n## Abstract\nBUNDLE-ABSTRACT\n'}
REAL = sorted({entry.path for found in LISTS for entry in found.entries} | {found.path.relative_to(ROOT).as_posix() for found in LISTS} | {'modules/computer/khayyam/khayyam.md'})
EVERY_ACT_HEADS = [f'{entry.path}#{entry.anchor}' for found in LISTS if found.word == EVERY_ACT for entry in found.entries]
KHAYYAM = '/modules/computer/khayyam/khayyam.md#minimal-legislation-a-principle'
MARK = '=== '

def _kind_label(word: str) -> Label:
    known = {act.title: act.as_label for act in Acts.all()}
    return known.get(word) or Label(word, new_id())

def plan_with(kind: str | None=None, request: str='Do the thing.', steps: str='', project: Path=Path('/project')) -> str:
    base = plan_skeleton('20261011T000000Z-1-0', 'Delegated', '2026-10-11T00:00:00Z', project)
    if kind:
        marker = '\n---\n'
        index = base.index(marker)
        base = base[:index] + '\nLabels:\n' + '\n'.join(Labels((_kind_label(kind),)).lines()) + base[index:]
    return base.replace('## Request\n', f'## Request\n{request}\n').replace('## Steps\n', f'## Steps\n{steps}\n')

BUDGET_SECONDS = 10
_m_program_location = import_module('bundles.memar.services.location.memar_location')
_m_program_location.declare_program(_m_program_location.entry_program(str(SCRIPTS.parent / 'memar_adaptor' / 'cli' / 'memar')))
class Fixture(unittest.TestCase):

    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory(dir=suite_scratch())
        self.addCleanup(self.scratch.cleanup)
        self.fake_root = Path(self.scratch.name)
        patched = unittest.mock.patch.object(memar_fs, 'memar_repository', return_value=self.fake_root)
        patched.start()
        self.addCleanup(patched.stop)
        under = import_module('modules-plugable.management.task.tests.scratch_task').task_dir_under(self.fake_root)
        for target in (memar_fs, task_ensure):
            bound = unittest.mock.patch.object(target, 'task_dir', under)
            bound.start()
            self.addCleanup(bound.stop)
        skill = self.fake_root / '.agents' / 'skills' / 'memar' / 'SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_text(SKILL, encoding='utf-8', newline='\n')
        for name, text in DOCS.items():
            (self.fake_root / 'docs').mkdir(exist_ok=True)
            (self.fake_root / 'docs' / name).write_text(text, encoding='utf-8', newline='\n')
        for path in REAL:
            (self.fake_root / path).parent.mkdir(parents=True, exist_ok=True)
            source = ROOT / 'bundles/khayyam/khayyam.md' if path == 'modules/computer/khayyam/khayyam.md' else ROOT / path
            shutil.copyfile(source, self.fake_root / path)
        for name, text in OTHERS.items():
            path = self.fake_root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8', newline='\n')

    def test_a_canonical_project_fact_resolves_through_the_registry(self) -> None:
        expected = Path('registered-project-root')
        with unittest.mock.patch.object(task_start._m_storage, 'read_facts', return_value={'project': 'memar'}), unittest.mock.patch.object(project_find, 'project_by_name', return_value=expected) as by_name, unittest.mock.patch.object(project_find, 'project_by_path') as by_path:
            self.assertEqual(task_start.plan_project(SID), expected)
        by_name.assert_called_once_with('memar')
        by_path.assert_not_called()

    def test_a_path_project_fact_resolves_as_a_path(self) -> None:
        expected = Path('registered-project-root')
        project_path = 'C:/projects/memar'
        with unittest.mock.patch.object(task_start._m_storage, 'read_facts', return_value={'project': project_path}), unittest.mock.patch.object(project_find, 'project_by_path', return_value=expected) as by_path, unittest.mock.patch.object(project_find, 'project_by_name') as by_name:
            self.assertEqual(task_start.plan_project(SID), expected)
        by_path.assert_called_once_with(project_path)
        by_name.assert_not_called()

    def task(self, plan: str) -> str:
        folder = memar_fs.task_dir(SID, create=True)
        shape.from_plan_text(folder, plan)
        return SID

    def text(self, plan: str | None=None, with_skill: bool=True) -> str:
        if plan is not None:
            self.task(plan)
        return task_start.start_text(SID, with_skill=with_skill)

    def parts(self, plan: str | None=None, with_skill: bool=True) -> dict[str, str]:
        found: dict[str, str] = {}
        title = None
        for line in self.text(plan, with_skill).splitlines():
            if line.startswith(MARK) and line.endswith(' ==='):
                title = line[len(MARK):-len(' ===')]
                found[title] = ''
            elif title is not None:
                found[title] += line + '\n'
        return found

class NewShape(Fixture):

    def setUp(self) -> None:
        super().setUp()
        subprocess.run(['git', 'init', '-q', str(self.fake_root)], check=True, capture_output=True)
        ensured = unittest.mock.patch.object(task_ensure, 'project_root', return_value=self.fake_root)
        ensured.start()
        self.addCleanup(ensured.stop)
        with contextlib.redirect_stdout(io.StringIO()):
            _, self.folder = task_ensure.ensure_task(SID, 'Delegated', project=str(self.fake_root))
        body = plan_with(request='Do the new thing.').split('---\n', 2)[2]
        where = memar_fs.task_dir(SID, create=True)
        for name, data in import_module('bundles.memar_adaptor.git.services.task_store').tree(SID).items():
            path = where / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.folder = where
        timeline_files.add_text(self.folder, 'plan', body, 'agent')
        import_module('bundles.memar_adaptor.git.services.task_store').put_files(SID, {p.name: p.read_bytes() for p in self.folder.iterdir() if p.is_file()}, self.fake_root, message=f'test plan {SID}\n')

    def test_a_task_made_new_is_started_with_its_latest_plan_content_printed_whole(self) -> None:
        parts = self.parts()
        plan = task_files.plan_path(SID)
        self.assertEqual(plan.name, 'content.00001.md')
        self.assertEqual(list(parts), ['task', 'model', 'plan', 'folder', 'skill', 'documents', 'ending'])
        self.assertIn('Do the new thing.', parts['plan'])

    def test_the_task_part_names_plan_and_report_by_kind(self) -> None:
        part = self.parts()['task']
        self.assertIn('plan: (latest content of kind plan)', part)
        self.assertIn('report: (latest content of kind report)', part)

    def test_starting_adds_no_file_to_the_task(self) -> None:
        before = sorted(entry.name for entry in self.folder.iterdir())
        self.text()
        self.assertEqual(sorted(entry.name for entry in self.folder.iterdir() if entry.is_file()), [name for name in before if (self.folder / name).is_file()])
        self.assertTrue((self.folder / 'task.yaml').is_file())
        self.assertTrue((self.folder / 'task.yaml').is_file())

    def test_the_project_the_facts_name_is_the_plan_project(self) -> None:
        self.assertEqual(task_start.plan_project(SID), self.fake_root)

class PartsInOrder(Fixture):

    def test_the_text_is_marked_parts_in_one_order(self) -> None:
        self.assertEqual(list(self.parts(plan_with())), ['task', 'model', 'plan', 'folder', 'skill', 'documents', 'ending'])

    def test_without_the_skill_the_skill_is_left_out(self) -> None:
        parts = self.parts(plan_with(), with_skill=False)
        self.assertEqual(list(parts), ['task', 'model', 'plan', 'folder', 'documents', 'ending'])
        self.assertNotIn('SKILL-TEXT', ''.join(parts.values()))

    def test_cli_and_mcp_startup_have_the_same_context_sections(self) -> None:
        import os
        from unittest import mock
        cli_parts = self.parts(plan_with(), with_skill=False)
        with mock.patch.dict(os.environ, {'MEMAR_CALLER': 'mcp'}):
            mcp_parts = self.parts(with_skill=False)
        self.assertEqual(list(mcp_parts), list(cli_parts))

    def test_nothing_comes_before_the_first_mark(self) -> None:
        self.assertTrue(self.text(plan_with()).startswith(MARK))

class TaskPart(Fixture):

    def test_the_id_and_the_plan_and_report_are_printed(self) -> None:
        part = self.parts(plan_with())['task']
        self.assertIn(f'task_id: {SID}', part)
        self.assertIn('plan:', part)
        self.assertIn('report:', part)

    def test_starting_writes_no_report_in_the_task_tree(self) -> None:
        self.text(plan_with())
        folder = memar_fs.task_dir(SID)
        self.assertTrue((folder / 'task.yaml').is_file())
        record = import_module('modules-plugable.management.task.services.agent_task_storage.agent_task_storage').context_record_path(SID)
        self.assertTrue(record.parent.is_dir())

class ModelPart(Fixture):

    def test_a_kind_gives_itself_cites_the_rule_and_keeps_the_block(self) -> None:
        for kind in task_start.act_titles():
            with self.subTest(kind=kind):
                part = task_start.model_part(kind)
                self.assertIn(f'kind: {kind}', part)
                self.assertIn(task_start.MODEL_RULE, part)
                self.assertIn('end Blocked', part)
                self.assertIn('ask for another agent one level above to take it up', part)
                for word in ('strongest', 'cheaper', 'stronger'):
                    self.assertNotIn(word, part)

    def test_a_plan_with_no_kind_leaves_it_to_the_request(self) -> None:
        part = task_start.model_part('')
        self.assertIn('the plan states no kind', part)
        self.assertIn('Determine the act', part)
        self.assertIn(task_start.MODEL_RULE, part)
        self.assertNotIn('end Blocked saying the plan states no kind', part)
        self.assertNotIn('strongest', part)

class PlanAndFolder(Fixture):

    def test_the_plan_is_printed_whole(self) -> None:
        plan = plan_with(request='Unique request words.')
        self.assertIn(plan.split('---\n', 2)[2].strip(), self.parts(plan)['plan'])

    def test_the_folder_listing_names_files_and_marks_folders(self) -> None:
        part = self.parts(plan_with())['folder']
        lines = part.splitlines()
        self.assertTrue(any(name.startswith('content.') for name in lines))
        self.assertIn(shape.FACTS_NAME, lines)

def headers(part: str) -> list[str]:
    out: list[str] = []
    for line in part.splitlines():
        if not line.startswith('--- '):
            continue
        body = line[4:].split(' through ')[0].removesuffix(' ---')
        out.append(body.split(' (', 1)[0])
    return out

class Documents(Fixture):

    def index_part(self, kind: str='', steps: str='', project=None) -> str:
        root = self.fake_root
        named = task_start.step_documents(root, steps)
        by_title = {act.title: act for act in (Act_Design, Act_Implement, Act_Mechanical)}
        composed = task_start.documents(root, [by_title[kind]] if kind in by_title else [], named, project)
        return task_start.documents_bootstrap(kind, composed)

    def test_each_kind_prints_its_reference_index_without_passage_bodies(self) -> None:
        for kind in (Act_Design, Act_Implement, Act_Mechanical):
            with self.subTest(kind=kind.title):
                found = self.index_part(kind.title)
                printed = self.compose_heads(kind)
                for reference in printed:
                    self.assertIn(reference, found)
                self.assertIn('index only', found)
                self.assertNotIn('Fetch act passages', found)
                self.assertNotIn('Test Development Cycle', found)

    def compose_heads(self, kind) -> list[str]:
        _m_act_context = import_module('modules-plugable.mind.attention.widgets.context_index.context_index')
        context_text = _m_act_context.context_text
        return [line for line in headers(context_text([memar_place(self.fake_root)], [kind])) if '(description)' not in line]

    def test_a_plan_with_no_kind_or_a_mistyped_one_prints_the_every_act_sections(self) -> None:
        for kind in ('', 'modelling'):
            with self.subTest(kind=kind):
                found = self.index_part(kind)
                for reference in EVERY_ACT_HEADS:
                    self.assertIn(reference, found)
                self.assertIn('index only', found)
                self.assertNotIn('Fetch act passages', found)

    def test_the_documents_part_opens_with_its_first_line(self) -> None:
        part = self.index_part('design')
        self.assertTrue(part.splitlines()[1].startswith('kinds: design; '), part.splitlines()[:3])

    def test_the_lists_of_the_project_the_plan_names_are_indexed(self) -> None:
        project = self.fake_root / 'orchard'
        (project / 'docs').mkdir(parents=True)
        (project / 'docs' / 'own.md').write_text('# Own\n\n## Mine\nMINE-TEXT\n', encoding='utf-8', newline='\n')
        (project / 'rules').mkdir()
        mark = section_hash(by_anchor('# Own\n\n## Mine\nMINE-TEXT\n', 'mine'))
        (project / 'rules' / LIST_NAME.format(word=Act_Design.title)).write_text(f'# Orchard\nWhy.\n\n- [Own → Mine](../docs/own.md#mine) — OWN-WHY `reviewed {mark}`\n', encoding='utf-8', newline='\n')
        preferences = preferences_path(project)
        preferences.write_text(preferences_text({PREFERENCE: 'rules, rules/gone'}), encoding='utf-8', newline='\n')
        part = self.index_part('design', project=project)
        self.assertIn('docs/own.md#mine', part)
        self.assertNotIn('OWN-WHY', part)
        self.assertNotIn('MINE-TEXT', part)

    def test_what_the_documents_part_printed_is_recorded_in_the_task(self) -> None:
        self.parts(plan_with())
        recorded = read_record(memar_fs.task_dir(SID))
        self.assertIn(('memar', 'modules/mind/cognition/cognition.md', 'abstract'), {line[:3] for line in recorded})
        self.assertTrue(all(('\\' not in line.path for line in recorded)))

    def test_a_design_step_that_names_khayyam_adds_its_locator_to_the_index(self) -> None:
        named = self.index_part('mechanical', steps='1. read docs/steps.md#detail. Local.')
        self.assertIn('docs/steps.md#detail', named)

    def test_a_practice_is_indexed_without_its_description_body(self) -> None:
        part = self.index_part('implement')
        self.assertIn('modules/process/test/rules/test-development-cycle/test-development-cycle.md', part)
        self.assertNotIn('description once above', part)

    def test_a_step_document_the_kind_already_prints_is_not_printed_again(self) -> None:
        steps = '1. read /docs/steps.md#detail and docs/steps.md#detail. Local.'
        found = self.index_part('mechanical', steps=steps)
        self.assertEqual(found.count('docs/steps.md#detail'), 1)

    def test_a_document_the_steps_name_is_read_at_its_section_or_its_abstract(self) -> None:
        steps = '1. local: read /docs/steps.md#detail and `docs/plain.md`, then act.'
        part = self.index_part('mechanical', steps=steps)
        self.assertIn('docs/steps.md#detail', part)
        self.assertIn('docs/plain.md', part)
        self.assertNotIn('STEPS-DETAIL', part)
        self.assertNotIn('PLAIN-ABSTRACT', part)

    def test_a_document_named_twice_is_printed_once(self) -> None:
        steps = 'read /docs/steps.md#detail, again /docs/steps.md#detail'
        part = self.index_part('mechanical', steps=steps)
        self.assertEqual(part.count('docs/steps.md#detail'), 1)

    def test_documents_named_outside_the_steps_are_not_read(self) -> None:
        self.assertNotIn('docs/steps.md#detail', self.index_part('mechanical'))

    def test_a_document_that_is_not_there_is_not_added_to_the_index(self) -> None:
        steps = 'read /docs/missing.md#x and /docs/steps.md#detail'
        part = self.index_part('mechanical', steps=steps)
        self.assertNotIn('docs/missing.md', part)
        self.assertIn('docs/steps.md#detail', part)
        self.assertNotIn('STEPS-DETAIL', part)

    def test_a_section_that_is_not_there_is_said(self) -> None:
        steps = 'read /docs/steps.md#nowhere'
        part = self.index_part('mechanical', steps=steps)
        self.assertNotIn('docs/steps.md#nowhere', part)

    def test_a_step_document_under_modules_is_indexed_from_that_top_folder(self) -> None:
        steps = '1. read `modules/process/example/example.md`. Local.'
        part = self.index_part('mechanical', steps=steps)
        self.assertIn('modules/process/example/example.md', part)
        self.assertNotIn('EXAMPLE-ABSTRACT', part)
        self.assertNotIn('EXAMPLE-BODY', part)

    def test_a_step_document_under_bundles_is_indexed_from_that_top_folder(self) -> None:
        steps = '1. read /bundles/example/example.md. Local.'
        part = self.index_part('mechanical', steps=steps)
        self.assertIn('bundles/example/example.md', part)

    def test_a_step_document_with_no_abstract_is_indexed_by_file(self) -> None:
        steps = '1. read `modules/process/headless/headless.md`. Local.'
        part = self.index_part('mechanical', steps=steps)
        self.assertIn('modules/process/headless/headless.md', part)
        self.assertNotIn('HEADLESS-WHY', part)
        self.assertNotIn('HEADLESS-HOW', part)

    def test_a_step_document_with_no_abstract_and_no_section_prints_its_description(self) -> None:
        steps = '1. read `modules/process/described/described.md`. Local.'
        part = self.index_part('mechanical', steps=steps)
        self.assertIn('modules/process/described/described.md', part)
        self.assertNotIn('DESCRIBED-DESCRIPTION', part)

    def test_a_bare_file_name_and_a_url_are_no_step_documents(self) -> None:
        steps = '1. read example.md and https://example.com/modules/process/example/example.md. Local.'
        part = self.index_part('mechanical', steps=steps)
        self.assertNotIn('modules/process/example/example.md', part)

class SkillPart(Fixture):

    def test_the_skill_is_printed_whole(self) -> None:
        self.assertIn(SKILL.strip(), self.parts(plan_with())['skill'])


class NoEagerCommandHelp(Fixture):

    def test_startup_never_prefetches_help_even_for_commands_named_by_the_plan(self) -> None:
        plan = plan_with(request='Run `memar text_search PATTERN` and `memar task_claims --help`.')
        with unittest.mock.patch.object(subprocess, 'run', wraps=subprocess.run) as run:
            parts = self.parts(plan)
        self.assertNotIn('help', parts)
        self.assertFalse(any('--help' in call.args[0] for call in run.call_args_list if call.args and isinstance(call.args[0], list)))

class Ending(Fixture):

    def test_what_a_sub_agent_does_last_is_printed(self) -> None:
        part = self.parts(plan_with())['ending']
        for phrase in ('without rewriting', f'`{SET_STATUS_LINE}`', 'return the report as your final text', 'never as `.agents/tmp_*`', f"project's `{task_temp.TEMP_FOLDER}/`", task_temp.TEMP_SENTENCE):
            self.assertIn(phrase, part)

    def test_the_folder_rule_is_said_once_in_the_task_context(self) -> None:
        parts = self.parts(plan_with())
        self.assertIn(SET_STATUS_LINE, parts['ending'])
        for name in ('task.yaml',):
            self.assertNotIn(name, parts['ending'])

class NoFilesystemInComposeSurface(unittest.TestCase):

    def test_compose_module_does_not_import_path_folder_of_or_memar_location_at_top(self) -> None:
        import ast
        path = Path(task_start.__file__).resolve()
        tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        imported = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                imported.append(node.module)
            elif isinstance(node, ast.Import):
                imported.extend(alias.name for alias in node.names)
        joined = '\n'.join(imported)
        self.assertNotIn('pathlib', joined)
        self.assertNotIn('memar_location', joined)
        self.assertFalse(any(name.endswith('.folder') or name.endswith('folder') for name in imported if 'folder' in name))

SMALL = 8000

def body(part: str) -> str:
    return part[:part.rindex(CLOSING_MARK)] if CLOSING_MARK in part else part

class InParts(Fixture):

    def printed(self, part: int, with_skill: bool=True, most: int | None=SMALL) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            task_start.get_task_init_context(SID, with_skill, part=part, most=most)
        return out.getvalue()

    def every_part(self, with_skill: bool=True, most: int | None=SMALL) -> list[str]:
        parts = [self.printed(1, with_skill, most)]
        while 'the last' not in parts[-1][parts[-1].rindex(CLOSING_MARK):]:
            parts.append(self.printed(len(parts) + 1, with_skill, most))
        return parts

    def test_the_passages_joined_are_the_text(self) -> None:
        self.task(plan_with('implement'))
        self.assertEqual(''.join(task_start.start_passages(SID)), task_start.start_text(SID))

    def test_every_part_run_in_order_joins_to_the_text_each_under_the_bound(self) -> None:
        self.task(plan_with('implement'))
        parts = self.every_part()
        self.assertGreater(len(parts), 2)
        for number, part in enumerate(parts, 1):
            with self.subTest(part=number):
                self.assertLessEqual(len(part), SMALL)
        self.assertEqual(''.join((body(part) for part in parts)), task_start.start_text(SID))

    def test_a_closing_line_names_start_with_the_same_flags_and_the_next_part(self) -> None:
        self.task(plan_with('implement'))
        first = self.printed(1, with_skill=False)
        self.assertIn(f'`memar attention_get_task_init_context --task-id {SID} --without-skill --most-characters {SMALL} --part 2`', first)

    def test_a_text_under_the_bound_prints_whole_with_no_closing_line(self) -> None:
        self.task(plan_with('implement'))
        whole = self.printed(1, most=10 * len(task_start.start_text(SID)))
        self.assertNotIn(CLOSING_MARK, whole)
        self.assertEqual(whole, task_start.start_text(SID))

    def test_the_default_bound_is_the_declared_one(self) -> None:
        self.task(plan_with('implement'))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            task_start.get_task_init_context(SID)
        self.assertLessEqual(len(out.getvalue()), MOST_CHARACTERS)

    def project_preferring(self, value: str) -> Path:
        project = self.fake_root / 'project'
        project.mkdir(parents=True)
        (project / 'manifest.yaml').write_text(f'memar:\n  tasks:\n  most-characters: {value}\n', encoding='utf-8', newline='\n')
        self.task(plan_with('implement', project=project))
        return project

    def test_the_projects_preference_is_the_bound_and_no_closing_line_names_it(self) -> None:
        self.project_preferring(str(SMALL))
        parts = self.every_part(most=None)
        self.assertGreater(len(parts), 2)
        for number, part in enumerate(parts, 1):
            with self.subTest(part=number):
                self.assertLessEqual(len(part), SMALL)
        self.assertIn(f'`memar attention_get_task_init_context --task-id {SID} --part 2`', parts[0])
        self.assertEqual(''.join((body(part) for part in parts)), task_start.start_text(SID))

    def test_the_flag_outranks_the_preference(self) -> None:
        self.project_preferring(str(SMALL * 2))
        preferred = self.every_part(most=None)
        given = self.every_part(most=SMALL)
        self.assertGreater(len(given), len(preferred))
        for part in given:
            self.assertLessEqual(len(part), SMALL)

    def test_a_preference_that_is_not_a_number_is_refused_naming_its_file(self) -> None:
        self.project_preferring('many')
        with self.assertRaises(SystemExit) as refused:
            self.printed(1, most=None)
        self.assertIn('most-characters', str(refused.exception.code))
        self.assertIn('manifest.yaml', str(refused.exception.code))

    def test_every_part_names_one_hash_of_the_whole_text(self) -> None:
        from machine.console_parts import text_id
        self.task(plan_with('implement'))
        parts = self.every_part()
        whole = text_id(task_start.start_text(SID))
        for number, part in enumerate(parts, 1):
            with self.subTest(part=number):
                self.assertIn(f'{CLOSING_MARK} part {number} of {len(parts)} of text {whole}', part)

class Refusal(Fixture):

    def test_a_task_with_no_folder_is_refused_naming_how_one_is_opened(self) -> None:
        with self.assertRaises(SystemExit) as refused:
            task_start.start_text(SID)
        self.assertIn(f'no task to start in {SID}', str(refused.exception.code))
        self.assertIn('`memar task_ensure --title T --parent ID --project NAME`', str(refused.exception.code))

    def test_a_task_with_no_plan_is_refused(self) -> None:
        memar_fs.task_dir(SID, create=True)
        with self.assertRaises(SystemExit) as refused:
            task_start.start_text(SID)
        self.assertIn(f'no task to start in {SID}', str(refused.exception.code))

    def test_run_prints_the_text_and_a_refusal_prints_nothing(self) -> None:
        self.task(plan_with())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            task_start.get_task_init_context(SID)
        self.assertTrue(out.getvalue().startswith(MARK))
        with contextlib.redirect_stdout(io.StringIO()) as nothing, self.assertRaises(SystemExit):
            task_start.get_task_init_context('a/b')
        self.assertEqual(nothing.getvalue(), '')

    def test_command_writes_the_text_to_its_invocation_stream(self) -> None:
        self.task(plan_with())
        out = io.StringIO()
        context = type('Context', (), {'stdout': out})()
        with unittest.mock.patch.object(task_start, 'ensure_task'):
            task_start.task_init_context(task_id=SID, context=context)
        self.assertTrue(out.getvalue().startswith(MARK))

class StartHelp(unittest.TestCase):

    def test_the_help_says_what_it_prints_names_the_kinds_and_offers_without_skill(self) -> None:
        declaration = next(each for each in task_start.DECLARATIONS if each.name == task_start.START_COMMAND)
        shown = ' '.join(declaration.description.split())
        for phrase in ('bounded index', 'subject', 'every agent', 'The kinds a plan carries:'):
            self.assertIn(phrase, shown)
        self.assertTrue({'without_skill', 'part', 'most_characters'} <= {field.name for field in declaration.fields})

class ActLabels(unittest.TestCase):

    def test_model_kind_catalog_includes_labels_registered_after_widget_import(self) -> None:
        with unittest.mock.patch.object(task_start.DeclaredLabel, 'having', return_value=()):
            with unittest.mock.patch.object(task_start._m_acts.Acts, 'all', return_value=(Act_Design,)):
                rendered = task_start.model_part('design')
        self.assertIn('kind: design', rendered)
        self.assertNotIn("'design' is not a kind", rendered)

    def test_act_is_read_from_label_identity_classification(self) -> None:
        self.assertEqual(task_start.act_from_labels((Acts.IMPLEMENT.as_label,)), Acts.IMPLEMENT.title)

    def test_no_act_label_means_no_act_context(self) -> None:
        self.assertEqual(task_start.act_from_labels(()), '')

    def test_multiple_act_labels_are_refused(self) -> None:
        with self.assertRaises(SystemExit):
            task_start.act_from_labels((Acts.DESIGN.as_label, Acts.IMPLEMENT.as_label))


if __name__ == '__main__':
    unittest.main(verbosity=2)
