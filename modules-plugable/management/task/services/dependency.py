#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""modules-plugable/management/task/services/dependency.py — a plan's dependencies, declared once: the tasks that must be Complete before it can start.

A plan's `Depends_on` is the tasks it cannot start without, as
[Documentation → Citations](../../../modules-plugable/knowledge/documentation/documentation/documentation.md#citations)
uses the word for documents ("cannot be implemented or understood without the
cited work"), stronger in time for a task: it cannot start until each cited
task is Complete. The key is declared once, as `PlanKey.DEPENDS_ON`
(`plan_key`); its inverse, `Depends_for`, is declared here once and is
derived from the plans that cite a task, never written. Renaming either is
one edit.

What the type holds. The value is ids, comma-separated, on one line, each `ID`
for a task of the plan's own project or `project/ID` for one of another
project the owner works on beside it. A project is resolved the way
`memar software find` resolves a name and never guessed from a path; one that
does not resolve is refused, with why. Why a task waits goes in the plan's
Next, as before: the key holds ids alone.

When a dependency is met. The cited task's Status is Complete
([Status](../../../modules-plugable/knowledge/documentation/documentation/documentation.md#status):
only Complete is safe to depend on; the task holds that Status, and no plan or
report content repeats it). A task that no longer resolves (deleted, or archived
and gone from the project's records branch) is not met, and says so: it stays
unmet until the key is dropped. A closed task is read from its project's records
branch, where `archive` kept it (`task_branch`).

Cycles. A plan is refused a dependency that would let it be reached from
itself, at any length, and the refusal names the path. A cycle written by hand
is met when read: each task in it is unmet and the path is named.

This file only reads and checks. Writing the key is `task_plan_depends`,
the Status a dependency gives a task is `task_depends`.
"""
from __future__ import annotations
from modules.identity.identifier.spelling import text
from importlib import import_module
Label_Complete = import_module('modules-plugable.knowledge.label.status.labels.Complete').Label_Complete
import re
from pathlib import Path
from typing import ClassVar, Iterable, NamedTuple
from machine.console import fail
from modules.computer.software.services.project_find import project_by_name
from modules.computer.software.primitive.project_path import ProjectPath
_m_branch = import_module('bundles.memar_adaptor.git.services.branch')
read_from_branch = _m_branch.read
read_many_from_branch = _m_branch.read_many
held_on_branch = _m_branch.held
_m_task_files = import_module('modules-plugable.management.task.services.task_memory')
TASK_FACTS_NAME = _m_task_files.TASK_FACTS_NAME
has_task = _m_task_files.has_task
record_names = _m_task_files.record_names
record_of = _m_task_files.record_of
_m_folder = import_module('modules-plugable.management.task.services.folder')
folder_of = _m_folder.folder_of
_m_plan_text = import_module('modules-plugable.knowledge.documentation.plan.services.plan_text')
front_key = _m_plan_text.front_key
front_matter = _m_plan_text.front_matter
status_word = _m_plan_text.status_word
_m_plan_key = import_module('modules-plugable.knowledge.documentation.plan.primitive.plan_key')
PlanKey = _m_plan_key.PlanKey
_m_folder_read = import_module('modules-plugable.management.task.services.folder')
read_task = _m_folder_read.read_task
DEPENDS_FOR = 'Depends_for'
SEPARATOR = ','
PROJECT_SEPARATOR = '/'
ARROW = ' → '
_ID = re.compile('^[\\w.-]+$')

class Ref(NamedTuple):
    """One cited task: its id, and the name of its project when it is not the citing plan's own."""
    id: str
    project: str = ''

    def __str__(self) -> str:
        return f'{self.project}{PROJECT_SEPARATOR}{self.id}' if self.project else self.id

    @classmethod
    def read(cls, text: str) -> Ref | None:
        """TEXT as a reference, `ID` or `project/ID`; None when it is neither (a project is a name, never written as a path)."""
        word = text.strip()
        project, slash, task_id = word.rpartition(PROJECT_SEPARATOR)
        project = project.strip()
        if not _ID.match(task_id) or (slash and (not project or ProjectPath.written_like(project))):
            return None
        return cls(task_id, project)

    @classmethod
    def parse(cls, text: str) -> Ref:
        """TEXT as a reference; refused when it is none."""
        found = cls.read(text)
        if found is None:
            fail(f'{text!r} is not a task to depend on: write an id, or project{PROJECT_SEPARATOR}id for a task of another project')
        return found

class DependsOn(tuple):
    """A plan's dependencies: its `Depends_on` read as references, in the order written, none twice; empty when it has none."""
    KEY: ClassVar[PlanKey] = PlanKey.DEPENDS_ON

    @classmethod
    def normalized(cls, refs: Iterable[Ref]) -> DependsOn:
        """REFS, the first of each kept."""
        return cls(dict.fromkeys(refs))

    @classmethod
    def checked(cls, text: str) -> DependsOn:
        """TEXT as dependencies; refused when it holds a line break or a word that is not a reference. Empty is none."""
        if '\n' in text or '\r' in text:
            fail(f'{cls.KEY.written} is one line; this one holds a line break')
        words = [word for word in text.split(SEPARATOR) if word.strip()]
        return cls.normalized((Ref.parse(word) for word in words))

    @classmethod
    def of(cls, front: dict[str, str] | None) -> DependsOn:
        """The dependencies FRONT matter gives its plan; a word that is no reference is left out, since reading never refuses."""
        refs = [ref for word in (front or {}).get(cls.KEY.key, '').split(SEPARATOR) if (ref := Ref.read(word))]
        return cls.normalized(refs)

    def text(self) -> str:
        """The dependencies as the plan writes them: the references joined, one line."""
        return f'{SEPARATOR} '.join((str(ref) for ref in self))

    def ids(self) -> list[str]:
        return [ref.id for ref in self]

class Found(NamedTuple):
    """A cited task that resolved: what its task Status is."""
    id: str
    front: dict[str, str] | None
    status: str
    project: Path | None

    @property
    def met(self) -> bool:
        """Whether it is safe to depend on: its task Status is Complete."""
        return self.status == Label_Complete.key

    @property
    def state(self) -> str:
        """How it stands, for the reason an unmet dependency prints."""
        return self.status or 'without a status'

def _front_status(data: bytes) -> tuple[dict[str, str] | None, str]:
    """The front matter of the record DATA, keys lowercased as `read_plan` does, and its status."""
    lines = data.decode('utf-8-sig', 'replace').splitlines()
    front, _ = front_matter(lines)
    if front is not None:
        front = {name.lower(): value for name, value in front.items() if name == front_key(name)}
    return (front, status_word((front or {}).get('status', '')))

class Reader:
    """Resolves references and reads what the cited tasks say; remembers what it read, so one run reads each only once.

    HOME is the project of the plan being checked, where a reference without a
    project is looked for on the records branch once its folder is gone.
    """

    def __init__(self, home: Path | None) -> None:
        self.home = home
        self._projects: dict[str, Path | str] = {}
        self._found: dict[tuple[str, Path | None], Found | str] = {}

    def project(self, name: str) -> Path | str:
        """The folder of the project NAME names, else why it does not resolve."""
        if name not in self._projects:
            try:
                self._projects[name] = project_by_name(name)
            except SystemExit as refused:
                self._projects[name] = str(refused.code).removeprefix('error: ')
        return self._projects[name]

    def find(self, ref: Ref, home: Path | None=None) -> Found | str:
        """The task REF cites, else why it cannot be found; a local reference is looked for from HOME, else from the reader's."""
        home = home or self.home
        where: Path | str | None = self.project(ref.project) if ref.project else home
        key = (str(ref), where if isinstance(where, Path) else None)
        if key not in self._found:
            self._found[key] = self._resolve(ref, where)
        return self._found[key]

    def _resolve(self, ref: Ref, where: Path | str | None) -> Found | str:
        if isinstance(where, str):
            return f'project {ref.project} does not resolve: {where}'
        try:
            folder = folder_of(ref.id)
        except SystemExit as refused:
            return str(refused.code).removeprefix('error: ')
        # A scratch folder is only a fallback when no records project was
        # supplied. A same-named task in another project must never win.
        if where is None and folder.is_dir() and has_task(folder):
            task = read_task(folder)
            named = (task.front or {}).get(PlanKey.PROJECT.key, '').strip()
            status = import_module('modules-plugable.management.task.services.task_thing_services').read_status_key(task.id, Path(named) if named else where)
            return Found(ref.id, task.front, status, Path(named) if named else where)
        if where is None and not ref.project:
            where = import_module('bundles.memar_adaptor.git.services.task_store').records_project()
        if where is not None:
            # TODO(memory-port): one git start per cited task is still one start per record; read all cited tasks in one batch (task 20261023-T074643Z-5420).
            held = read_many_from_branch(where, ref.id, [TASK_FACTS_NAME])
            if TASK_FACTS_NAME in held:
                held = read_many_from_branch(where, ref.id, record_names(held_on_branch(where, ref.id)))
                record = record_of(held)
                if record is None:
                    return Found(ref.id, None, '', where)
                front, _legacy = record
                project = where if isinstance(where, Path) else None
                status = _legacy
                if project is not None:
                    read_mod = import_module('modules-plugable.management.task.services.task_thing_services')
                    try:
                        status = read_mod.read_status_key(ref.id, project)
                    except SystemExit:
                        thing_id_of = import_module('modules-plugable.management.task.services.task_identifier').of_folder
                        held = read_mod.registry().get_by_id(read_mod.SERVICE_READ_STATUS).Invoke(thing=text(thing_id_of(ref.id)), project=project)
                        status = read_mod._status_key(held)
                return Found(ref.id, front, status, project or where)
        return "cannot be found: it has no task folder, and the project's records branch holds nothing for it"

    def unmet(self, refs: Iterable[Ref], home: Path | None=None) -> list[str]:
        """Each of REFS that is not met, as `ref (how it stands)`; none when every one is."""
        reasons = []
        for ref in refs:
            found = self.find(ref, home)
            if isinstance(found, str):
                reasons.append(f'{ref} ({found})')
            elif not found.met:
                reasons.append(f'{ref} ({found.state})')
        return reasons

    def cycle(self, start: str, refs: Iterable[Ref], home: Path | None=None) -> list[str] | None:
        """The path from START back to START through REFS and what they depend on, e.g. [A, B, A]; None when there is none."""
        seen: set[str] = set()

        def walk(path: list[str], refs: Iterable[Ref], home: Path | None) -> list[str] | None:
            for ref in refs:
                if ref.id == start:
                    return [*path, start]
                if ref.id in seen:
                    continue
                seen.add(ref.id)
                found = self.find(ref, home)
                if isinstance(found, str):
                    continue
                inner = walk([*path, ref.id], DependsOn.of(found.front), found.project or home)
                if inner:
                    return inner
            return None
        return walk([start], refs, home)

def refused_for_writing(task_id: str, refs: DependsOn, reader: Reader, added: DependsOn | None=None) -> None:
    """Refuse REFS as the dependencies of TASK_ID unless each of ADDED (all of REFS when not given) resolves and none makes a cycle.

    Written once, when the key is written: a task that depends on itself,
    one that cannot be found, a project that does not resolve, and a cycle of
    any length through all of REFS. A dependency already in the key that no
    longer resolves is not refused again when another is added: it is dropped.
    """
    for ref in refs if added is None else added:
        if ref.id == task_id:
            fail(f'task {task_id} cannot depend on itself')
        found = reader.find(ref)
        if isinstance(found, str):
            fail(f'{DependsOn.KEY.written} {ref}: {found}; a dependency is written only for a task that is there')
    path = reader.cycle(task_id, refs)
    if path:
        fail(f'{DependsOn.KEY.written} would make a cycle: {ARROW.join(path)}')

def dependents(task_id: str, tasks: Iterable) -> list[str]:
    """The ids of TASKS whose plan cites TASK_ID: the `Depends_for` of that task, derived and never written."""
    return [task.id for task in tasks if task_id in DependsOn.of(task.front).ids()]
