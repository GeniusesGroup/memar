#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""`memar attention_get_act_context` — audit the complete Normative References lists for act kinds.

Prints the Agency-owned composition (`act_context`): every indexed section the Content
lists name for the kinds given. Task startup prints only the bounded index; ordinary
step work selects governing sections by subject.

**`--after` needs `--task-id`.** What a context printed is recorded through
act_context's one storage method; `--after` leaves out only what that record
holds as printed with the section's hash as it reads now.
"""
from __future__ import annotations
from importlib import import_module
import argparse
from machine.console_parts import add_part_arguments
from bundles.memar_adaptor.cli.call_names import call_of_module
from modules.computer.software.services.project_find import add_project_flags
from modules.computer.software.primitive.project_name import ProjectName
from modules.computer.software.primitive.project_path import ProjectPath
from modules.computer.software.edges.manifest.services.preferences import MOST_CHARACTERS_KEY, PREFERENCES_RELATIVE
_m_acts = import_module('modules-plugable.management.task.labels.acts.acts')
Acts = _m_acts.Acts
_m_task_id = import_module('modules-plugable.management.task.primitive.task_id')
TaskId = _m_task_id.TaskId
COMMAND = 'get-act-context'
CALL = call_of_module(__name__, COMMAND)
TASK_FLAG = '--task-id'
AFTER_FLAG = '--after'
AFTER_REFUSED = f"{AFTER_FLAG} needs {TASK_FLAG}: the record of what was printed is the task's"

def _word(value: str) -> str:
    return f'"{value}"' if any((character.isspace() for character in value)) else value

def _kinds_listing() -> str:
    return '\n'.join((f'  {kind.title}: {kind.Overview()}' for kind in Acts.all()))

def describe(verbs):
    parser = verbs.add_parser(COMMAND, help="audit the complete Normative References lists for act kinds", description=f"""Print every section the normative references of the given kinds index, the lists in\nmodules/knowledge/content/rules/normative_references/: the every-act list's, then each kind's in the\norder given, each section once under a line naming it and its entry's why, and a Practice's\ndescription once above its first section. This full-list audit is for tasks that explicitly\ncompare or review the complete index; ordinary task startup prints a bounded index and step\nwork selects governing sections by subject. The first line counts what this audit holds.\n\nWith {TASK_FLAG}, what is printed is recorded for that task; {AFTER_FLAG} K0\nthen leaves out the sections of K0's lists that record holds as printed with the same hash,\nso a section changed since, or added since, prints. {AFTER_FLAG} without {TASK_FLAG} is refused.\n\nA text too long for one tool output prints in ordered parts, each at most --most-characters\nlong: each part but the last ends with the exact command for the next (--part N), to run\nat once; read every part before acting. The same kinds print the same parts, and each\npart says "part N of M of text H", H a hash of the whole text: a part naming another H\nis of another version of it.\n\nThe kinds, and when each applies:\n{_kinds_listing()}""")
    add_project_flags(parser, 'the project whose preferences set the most characters a part holds')
    parser.add_argument('--kind', action='append', required=True, choices=Acts.titles(), metavar='K', help='a kind of act whose sections to print; repeat for several')
    parser.add_argument(AFTER_FLAG, action='append', default=[], choices=Acts.titles(), metavar='K0', help=f'a kind whose sections were already read in the task {TASK_FLAG} names; repeat for several')
    TaskId.add_flag(parser, 'the task this context is printed for: what it prints is recorded there, and --after reads that record')
    add_part_arguments(parser, f'the `{MOST_CHARACTERS_KEY}` in the {PREFERENCES_RELATIVE.as_posix()} of the project named')
    return run

def run(args: argparse.Namespace) -> None:
    from machine.console import fail
    from machine.console_parts import bound, cut, next_command, print_part
    from modules.knowledge.content.services.reference import content_root
    from modules.computer.software.services.project_find import project_from_args
    from modules.computer.software.edges.manifest.services.preferences import most_characters_preference
    act_context = import_module('modules-plugable.mind.attention.widgets.context_index.context_index')
    _folder = import_module('modules-plugable.management.task.services.folder')
    if args.after and args.task_id is None:
        fail(AFTER_REFUSED)
    task_id = None
    if args.task_id is not None:
        if not (_folder.is_task_folder(args.task_id) or _folder.is_task_folder(_folder.folder_of(args.task_id))):
            fail(f'{TASK_FLAG} {args.task_id}: no such task folder')
        task_id = args.task_id
    kinds = [Acts.read(word) for word in args.kind]
    after = [Acts.read(word) for word in args.after]
    project = project_from_args(args)
    places, problems = act_context.context_places(content_root(), project)
    composed = act_context.context(places, kinds, after, act_context.read_record(task_id) if task_id else frozenset(), project_named=project is not None, place_problems=problems)
    blocks = composed.blocks
    if len(blocks) == 1:
        print(f"Every section {', '.join(args.kind)} requires was already printed for {', '.join(args.after)}.")
        return
    passages = [block + '\n\n' for block in blocks[:-1]] + [blocks[-1] + '\n']
    named = [ProjectName.FLAG, _word(args.project)] if args.project is not None else [ProjectPath.FLAG, _word(args.project_path)] if args.project_path is not None else []
    task = [TASK_FLAG, args.task_id] if args.task_id is not None else []
    words = ['memar', CALL, *(f'--kind {word}' for word in args.kind), *(f'{AFTER_FLAG} {word}' for word in args.after), *task, *named]
    preferred = most_characters_preference(project)
    print_part(passages, args, words, preferred)
    if task_id is not None and args.part == len(cut(passages, bound(args.most_characters, preferred), next_command(words, args.most_characters))):
        act_context.write_record(task_id, composed.printed)
