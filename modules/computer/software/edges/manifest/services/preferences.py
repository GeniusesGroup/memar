#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""modules/computer/software/edges/manifest/services/preferences.py — a project's Memar preferences: where they are, what they hold, and reading them.

What a project wants of Memar's tools is a `memar:` block in the project's own
manifest, `manifest.yaml` at its top folder: one indented `key: value` line per
key, each key named here. It is read by Memar's tools alone, never by an agent,
so it is data and not a document: no agent loads it, and nothing in it is
written for one. A preference agents should follow is a Memar rule or a line of
the project's AGENTS.md, not a key here.

    memar:
      tasks: work/tasks
      records: off

`tasks` is the folder new task folders are made in: a path relative to
the project's top folder, or an absolute one, but neither that top folder
itself nor a drive or filesystem root; unset, they are made in `.agents/tasks/`
inside the project, which git can stage so a branch switch does not drop them
silently. Memar's daily sweep never touches a task folder made in a project's
own location: keeping, committing, or deleting it is the project's. `records`
says whether a task's records — its whole folder except the claim, caches,
binary files, files over 256 KB that are not documents, and its own temp folder
— are kept on the records branch of the project's own repository by
`memar git_archive_task_records` (and added by the sweep before it moves a
folder): `on` or `off`; unset, they are. Nothing is pushed. `most-characters` is
the most characters one printed part of a long text holds, the text `memar attention_get_task_init_context` and `memar attention_get_act_context` print in ordered parts: a whole
number below the smallest output cut of the agent runtimes the project uses;
unset, Memar's default, `MOST_CHARACTERS` in machine/console_parts.py.
`normative_references` names the folders where the project's own lists of the
sections an act reads before it starts are kept, as Memar's rule Normative
References says: paths relative to the project's top folder, separated by
commas, each a folder inside the project and none the top folder itself.
`memory` says which adapter serves which class of nodes: `class=adapter`
pairs separated by commas, each class once, an adapter named by its module's
capability name, as Memory Record ("Binding adapters to classes",
`modules-plugable/computer/memory/record/record.md`) says; unset, no
class is bound, and opening one is refused. An adapter's own parameters are
keys its module declares, and so is the key of a module that consumes a class,
as the memory view's does; a key of a class takes the same form,
`class=value` pairs, read through `class_values_preference`.

The manifest is the project's own: `memar memar_install` neither creates nor writes
it. The block is read without a YAML library, the way a plan's front matter is
(`task_plan`): the line `memar:` at the left margin, then the indented
`key: value` lines below it, up to the next line at the margin; a key left
empty, `tasks:` alone, reads as unset, and the rest of the manifest is not
read. A file that is absent, has no block, or cannot be read sets nothing: what
a project has not said is Memar's default.
"""
from __future__ import annotations
from importlib import import_module
from enum import Enum
from pathlib import Path
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
from machine.console import fail
from machine.console_parts import MOST_FLAG
PREFERENCES_RELATIVE = Path('manifest.yaml')
BLOCK_KEY = 'memar'
NORMATIVE_REFERENCES_KEY = 'normative_references'
TASKS_KEY = 'tasks'
RECORDS_KEY = 'records'
MOST_CHARACTERS_KEY = MOST_FLAG.removeprefix('--')
MEMORY_KEY = 'memory'
FOLDER_SEPARATOR = ','
BINDING_SEPARATOR = ','
CLASS_ADAPTER_SEPARATOR = '='

class Records(Enum):
    """What the `records` key may say: keep a task's records in the project, or not."""
    ON = 'on'
    OFF = 'off'

    @classmethod
    def listing(cls) -> str:
        return ', '.join((f'`{each.value}`' for each in cls))

def preferences_text(values: dict[str, str]) -> str:
    """The `memar:` block of a manifest setting VALUES, keyed as this file names the keys."""
    return ''.join([f'{BLOCK_KEY}:\n', *(f'  {key}: {value}\n' for key, value in values.items())])

def preferences_path(project: Path) -> Path:
    """PROJECT's preferences file, whether or not it is there."""
    return project / PREFERENCES_RELATIVE

def read_preferences(project: Path) -> dict[str, str]:
    """The keys PROJECT's preferences file sets; none when it is absent or cannot be read."""
    path = preferences_path(project)
    try:
        lines = _m_fs_storage.Storage_File(path, watch_root=project).get_file_data().decode('utf-8-sig').splitlines()
    except (OSError, UnicodeDecodeError):
        return {}
    found: dict[str, str] = {}
    inside = False
    for line in lines:
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if line[:1] not in (' ', '\t'):
            inside = line.split('#', 1)[0].strip() == f'{BLOCK_KEY}:'
            continue
        if inside and ':' in line:
            key, value = line.split(':', 1)
            value = value.strip()
            if value:
                found[key.strip()] = value
    return found

def tasks_location(project: Path) -> Path | None:
    """The folder PROJECT's task folders are made in, or None for Memar's own.

    A relative value is under PROJECT's top folder; an absolute one is used as
    it is.
    """
    value = read_preferences(project).get(TASKS_KEY, '').strip().strip('"\'').strip()
    if not value:
        return None
    return project / value

def most_characters_preference(project: Path | None) -> int | None:
    """The most characters a printed part holds that PROJECT's preferences set; None when PROJECT is None or sets none.

    A value that is not a positive whole number is refused, naming the file:
    a bound silently dropped would cut the text where the project said it must not.
    """
    if project is None:
        return None
    value = read_preferences(project).get(MOST_CHARACTERS_KEY, '').strip().strip('"\'').strip()
    if not value:
        return None
    if not value.isdigit() or int(value) <= 0:
        fail(f'{preferences_path(project)}: {MOST_CHARACTERS_KEY} must be a positive whole number of characters, not {value!r}')
    return int(value)

def memory_binding_text(bindings: dict[str, str]) -> str:
    """The value of the `memory` key binding each class of BINDINGS to its adapter, in the order given."""
    return f'{BINDING_SEPARATOR} '.join((f'{name}{CLASS_ADAPTER_SEPARATOR}{adapter}' for name, adapter in bindings.items()))

def class_values_preference(project: Path, key: str) -> dict[str, str] | None:
    """The value PROJECT's KEY gives each class, in the order written: the form of `memory` and of an adapter's keys of
    a class, `class=value` pairs separated by commas, each class once. Empty when KEY is unset, None when its form is
    broken (a pair without both a class and a value, or a class named twice)."""
    text = read_preferences(project).get(key, '').strip().strip('"\'').strip()
    values: dict[str, str] = {}
    if not text:
        return values
    for pair in text.split(BINDING_SEPARATOR):
        name, separator, value = (each.strip() for each in pair.partition(CLASS_ADAPTER_SEPARATOR))
        if not separator or not name or (not value) or (CLASS_ADAPTER_SEPARATOR in value) or (name in values):
            return None
        values[name] = value
    return values

def memory_preference(project: Path) -> dict[str, str] | None:
    """The adapter PROJECT's `memory` key binds each class to, in the order written; empty when it is unset, None when
    its form is broken (a pair without both a class and an adapter, or a class bound twice)."""
    return class_values_preference(project, MEMORY_KEY)

def records_preference(project: Path) -> Records | None:
    """Whether PROJECT keeps its tasks' records: ON when its preferences say nothing, None for a value `records` may not take."""
    value = read_preferences(project).get(RECORDS_KEY, '').strip().strip('"\'').strip().lower()
    if not value:
        return Records.ON
    return next((each for each in Records if each.value == value), None)
