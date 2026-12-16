#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""modules/mind/language/text/services/text_search.py — `memar text_search`: where in the checkout's content a term occurs.

The corpus is the one `content_corpus` names — the whole checkout, less the
companions a reader is not sent into and the folders the project does not own —
so a search answers for the content and not for one folder of it. One pattern
prints every matching line; several print each file that holds all of them,
which is how a reader narrows a term too common to read line by line.

`--from` says which sources the corpus is made of (`CorpusSource`): the
documents and the code when it is not given, as before it existed; the tasks
only when named, read by `task_records.py`, each hit naming the task and
the file it came from. Whatever of the tasks could not be read is said on
standard error, so an empty answer is not taken for an absence.
"""
from __future__ import annotations
from machine.plugable_import import load as plugable_load
import argparse
import re
import sys
from pathlib import Path
from modules.mind.language.text.services.corpus import content_files
from modules.knowledge.content.services.reference import content_root, read_text

def describe(verbs):
    from modules.mind.language.text.primitive.corpus_source import CorpusSource
    from modules.computer.software.services.project_find import add_project_flags
    parser = verbs.add_parser('search', help='regex search the content of the checkout', description="Print where in the content each PATTERN, a regular expression matched in any case, occurs.\nOne pattern prints each matching line as path:line:text; several print each file that\nholds all of them as path:all-matched. A path that begins with the records branch, or that\nlies in a task folder, is a task's record: what that task wrote, never a ruling.\nWhat is read is chosen with --from; what of the tasks could not be read is said on\nstandard error. To rank sections by how alike they are to a text, use `memar text_find`.", formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('patterns', nargs='+')
    CorpusSource.add_flag(parser)
    add_project_flags(parser, "the project whose content is searched; without either, Memar's checkout")
    return run

def run(args: argparse.Namespace) -> None:
    from modules.mind.language.text.primitive.corpus_source import CorpusSource
    from modules.computer.software.services.project_find import project_from_args
    project = project_from_args(args)
    context = getattr(args, 'context', None)
    root = project if project is not None else (content_root() if context is None else content_root(working=context.cwd, environ=context.env))
    cmd_search(args, root, CorpusSource.chosen(args),
               stdout=sys.stdout if context is None else context.stdout,
               stderr=sys.stderr if context is None else context.stderr)

def cmd_search(args: argparse.Namespace, root: Path, sources=None, *, stdout=None, stderr=None) -> None:
    from modules.mind.language.text.primitive.corpus_source import CorpusSource
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    chosen = CorpusSource.default() if sources is None else tuple(sources)
    patterns = [re.compile(pattern, re.IGNORECASE) for pattern in args.patterns]
    for path in content_files(root, chosen):
        _print_matches(str(path.relative_to(root)), read_text(path, root), patterns, stdout=stdout)
    if CorpusSource.TASKS not in chosen:
        return
    _m_task_records = plugable_load('management.task.services.task_records')
    read_all = _m_task_records.read_all
    task_records = _m_task_records.task_records
    records, notes = task_records(root)
    texts = read_all(root, records)
    for record in records:
        if record.path in texts:
            _print_matches(record.path, texts[record.path], patterns, stdout=stdout)
    for note in notes:
        print(note, file=stderr)

def _print_matches(where: str, text: str, patterns: list[re.Pattern], *, stdout=None) -> None:
    stdout = sys.stdout if stdout is None else stdout
    if not all((pattern.search(text) for pattern in patterns)):
        return
    if len(patterns) > 1:
        print(f'{where}:all-matched', file=stdout)
        return
    for number, line in enumerate(text.splitlines(), start=1):
        if patterns[0].search(line):
            print(f'{where}:{number}:{line.strip()}', file=stdout)
