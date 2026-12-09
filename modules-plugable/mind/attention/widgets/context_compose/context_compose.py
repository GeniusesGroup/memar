#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import hashlib
import re
import sys
_m_set_status = import_module('modules-plugable.knowledge.label.status.services.set-status.set_status')
from bundles.memar_adaptor.cli.call_names import call_of_module
_m_status_face = import_module('modules-plugable.knowledge.label.status.services.status_of_thing')
SET_STATUS_LINE = f"memar {call_of_module(_m_status_face.__name__, 'set')} ID WORD --project NAME"
Steps = import_module('modules-plugable.knowledge.documentation.plan.primitive.steps').Steps
from machine.console import fail
from machine.console_parts import bound, next_command
from machine.console_parts import part_text as parted
from modules.knowledge.content.services.reference import content_root, read_text
from modules.knowledge.label.primitive.label import Label
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
_m_entity = import_module('modules.knowledge.content.primitive.addressable_entity')
AddressableEntity = _m_entity.AddressableEntity
_m_comp = import_module('modules-plugable.mind.attention.protocol.composition')
CompositionEntry = _m_comp.CompositionEntry
OrderedComposition = _m_comp.OrderedComposition
CompositionStore = _m_comp.CompositionStore
CompositionVersion = _m_comp.CompositionVersion
TakeupBinding = _m_comp.TakeupBinding
LAYER_STABLE = _m_comp.LAYER_STABLE
DEFAULT_STORE = _m_comp.DEFAULT_STORE
_m_resolve = import_module('modules-plugable.mind.attention.services.resolve_composition')
ResolveComposition = _m_resolve.ResolveComposition
_m_bind = import_module('modules-plugable.mind.attention.services.bind_takeup')
BindTakeup = _m_bind.BindTakeup
_m_serialize = import_module('bundles.memar_adaptor.llm_cache.widgets.serialize_for_intelligence.serialize_for_intelligence')
SerializeForIntelligence = _m_serialize.SerializeForIntelligence
_m_depends = import_module('modules-plugable.management.task.services.depends')
dependency_refusal = _m_depends.refusal
_m_storage = import_module('modules-plugable.management.task.services.agent_task_storage.agent_task_storage')
_m_temp = import_module('modules-plugable.management.task.services.temp')
TEMP_SENTENCE = _m_temp.TEMP_SENTENCE
_m_ensure = import_module('modules-plugable.management.task.services.ensure')
ensure_task = _m_ensure.ensure_task
from modules.computer.software.edges.manifest.services.preferences import MOST_CHARACTERS_KEY, PREFERENCES_RELATIVE, most_characters_preference
MODEL_RULE = '/modules-plugable/rights/agency/rules/model-follows-need/model-follows-need.md'
_m_act_context = import_module('modules-plugable.mind.attention.widgets.context_index.context_index')
Composed = _m_act_context.Composed
Ref = _m_act_context.Ref
context = _m_act_context.context
context_places = _m_act_context.context_places
write_record = _m_act_context.write_record
_m_acts = import_module('modules-plugable.management.task.labels.acts.acts')
_m_acts.Acts.all()
_m_act_label = import_module('modules-plugable.management.task.labels.acts.Act')
from modules.computer.software.primitive.project_name import ProjectName
from modules.computer.software.primitive.project_path import ProjectPath
from modules.process.service.primitive.call_name import call_name
_m_task_id = import_module('modules-plugable.management.task.primitive.task_id')
TaskId = _m_task_id.TaskId
START_COMMAND = 'get-task-init-context'
_INIT_CALL = call_of_module(
    'modules-plugable.mind.attention.widgets.context_compose.context_compose',
    START_COMMAND,
)
_RULES_CALL = call_of_module(
    'modules-plugable.mind.attention.widgets.rule_delivery.rule_delivery',
    'get-rules-for-subject',
)
_ACT_CONTEXT_CALL = call_of_module(
    'modules-plugable.mind.attention.widgets.context_index_audit.context_index_audit',
    'get-act-context',
)
STEP_DOCUMENT = re.compile('(?<![\\w./-])/?((?:docs|modules|modules-plugable|bundles|\\.agents)/[\\w./-]+?\\.md)(?:#([\\w-]+))?')
MARK = '==='
ENDING = f"Do what the plan's Request says, without rewriting that Request. A read-only step takes no development or modeling act, so beyond what this prints it reads only what its step needs.\nEnd with a report content (kind report) and Status: post the report through `memar conversation_post --timeline ID --kind report` with the text on standard input (or the verb's `text`), or `--content-file SCRATCHFILE` only under the project's `{_m_temp.TEMP_FOLDER}/` scratch root — never under `.agents/` and never as `.agents/tmp_*` — then set Status with `{SET_STATUS_LINE}`. Where you may only return text, return the report as your final text, and the delegating task posts it as kind report and sets Status before its next step.\n{TEMP_SENTENCE}\n- A text of a task is added as a new content with `memar conversation_post`, never written over; the current plan is the latest content of kind plan and the current report the latest of kind report; read them with `memar git_show_task_records` (by kind); a fact of a task (status, title, …) is changed through its task verbs, never by naming a facts filename."

class _Storage:

    def is_task(self, task_id: str) -> bool:
        return _m_storage.is_task_folder(task_id)

    def has_plan(self, task_id: str) -> bool:
        return _m_storage.has_plan(task_id)

    def plan_path(self, task_id: str):
        return _m_storage.plan_path(task_id)

    def report_path(self, task_id: str):
        return _m_storage.report_path(task_id)

    def plan_text(self, task_id: str) -> str:
        return _m_storage.plan_text(task_id)

    def plan_front(self, task_id: str):
        return _m_storage.plan_front(task_id)

    def tree_names(self, task_id: str) -> list[str]:
        return _m_storage.tree_names(task_id)

    def project_named(self, task_id: str):
        return _m_storage.project_named(task_id)

    def skill_relative(self):
        _m_fs = import_module('bundles.memar.services.location.memar_location')
        return f'{_m_fs.SKILL_RELATIVE}/SKILL.md'

    def skill_text(self, root) -> str:
        return read_text(root / self.skill_relative())

    def content_root(self):
        return content_root()

_storage = _Storage()

def marked_part(name: str, body: str) -> str:
    return marked_passages(name, [body])[0]

def marked_passages(name: str, blocks: list[str]) -> list[str]:
    kept = [block.strip() for block in blocks if block.strip()] or ['']
    kept[0] = f'{MARK} {name} {MARK}\n{kept[0]}'
    return [block + '\n' for block in kept]

def _task_part(task_id: str) -> str:
    return marked_part('task', f'task_id: {task_id}\nplan: (latest content of kind plan)\nreport: (latest content of kind report)')

def model_part(kind: str) -> str:
    rule = f'The model a task runs on follows what it needs, not its kind alone: the rule is {MODEL_RULE} (`memar fs_resolve_path {MODEL_RULE}` gives its path); the plan states the facts it reads.'
    too_weak = 'If you judge your reasoning too weak for this task, write that and why in its report, name the level you ran at and what it lacked, end Blocked, and ask for another agent one level above to take it up.'
    if kind in act_titles():
        body = f'kind: {kind}\n{rule} The kind is its starting point. {too_weak}'
    elif kind:
        body = f"kind: {kind}\n{kind!r} is not a kind; the kinds are {', '.join(act_titles())}. End Blocked saying so, for the task that handed you the task to correct it."
    else:
        body = f'kind: the plan states no kind.\n{rule} Determine the act from the work and fetch its required context before acting. {too_weak}'
    return marked_part('model', body)

def _folder_part(task_id: str) -> str:
    lines = _storage.tree_names(task_id)
    return marked_part('folder', '\n'.join(lines) if lines else '(no files on the records branch)')

def _heading_part(text: str, part: str) -> str:
    found: list[str] | None = None
    for line in text.splitlines():
        if line.startswith('## '):
            if found is not None:
                break
            if line[3:].strip() == part:
                found = []
        elif found is not None:
            found.append(line)
    return '\n'.join(found or []).strip()

def step_documents(root, steps: str) -> list:
    found = []
    for path, anchor in STEP_DOCUMENT.findall(steps):
        ref = Ref(root, path, anchor)
        if ref not in found:
            found.append(ref)
    return found

def documents(root, kinds: list, named: list, project) -> Composed:
    places, problems = context_places(root, project)
    return context(places, kinds, extra=named, project_named=project is not None, place_problems=problems)

def propose_startup_candidates(root, kind: str, steps_text: str, *, limit: int = 8) -> tuple[str, ...]:
    """Mechanically propose candidate Rule paths for the task's Act kind and step text."""
    subject = f'{kind} {steps_text}'.strip()
    if not subject:
        return ()
    _rgi = import_module('modules-plugable.mind.attention.services.rule_graph_index.rule_graph_index')
    page, _matched = _rgi.propose_rules_for_subject(
        root,
        subject,
        declared_labels=act_titles(),
        limit=limit,
    )
    return tuple(cand.identifier for cand in page.candidates)

def documents_bootstrap(kind: str, composed: Composed, *, proposed_rules: tuple[str, ...] = ()) -> str:
    if kind in act_titles():
        head = f'kinds: {kind}; index only — bodies are not dumped in init'
    elif kind:
        head = f'kinds: {kind!r} is not a kind; index only — bodies are not dumped in init'
    else:
        head = 'kinds: none; index only — bodies are not dumped in init'
    paths: list[str] = []
    indexed_docs: set[str] = set()
    for printed in composed.printed:
        indexed_docs.add(printed.path)
        paths.append(f'{printed.path}#{printed.anchor}' if printed.anchor else printed.path)
    fetch = f'This is a bounded reference index, not a passage dump. Before each step, call `memar {_RULES_CALL}` with its subject and read the governing sections needed for that step. Use `memar {_ACT_CONTEXT_CALL}` only when the task explicitly audits or compares a complete act list.'
    index = '\n'.join(paths) if paths else '(no index entries)'
    novel = [p for p in proposed_rules if p not in indexed_docs]
    extra = ('\nGraph-proposed rule candidates (Attention):\n' + '\n'.join(novel)) if novel else ''
    return marked_part('documents', f'{head}\n{fetch}\nIndex:\n{index}{extra}')

def _kinds(kind: str) -> list:
    found = DeclaredLabel.read_among(act_labels(), kind)
    return [found] if found else []


def act_labels() -> tuple[type, ...]:
    """Read the Agency's Act Labels from their Label_Act classification."""
    return _m_acts.Acts.all()


def act_titles() -> tuple[str, ...]:
    return tuple(label.title for label in act_labels())


def act_from_labels(labels) -> str:
    """Return the one Act Label attached to the current plan Content, if any."""
    act_kind = import_module('modules-plugable.management.task.labels.acts.Act').Label_Act
    found = []
    for label in labels:
        declared = DeclaredLabel.of(label)
        if declared is not None and act_kind in declared.labels:
            found.append(label.title)
    if len(found) > 1:
        fail('the plan Content carries multiple Act Labels; it must carry at most one')
    return found[0] if found else ''


def act_of_plan_content(task_id: str, project) -> str:
    """Read the current plan Content's Labels through the Label domain."""
    timeline = import_module('modules.management.timeline.services.timeline_files')
    folder = import_module('modules-plugable.management.task.services.folder').folder_of(task_id)
    current = timeline.latest_content(folder, 'plan')
    if current is None or not current.header.get('content') or project is None:
        return ''
    service_module = import_module('modules-plugable.knowledge.label.services.read-labels-service.read_labels_service')
    services = import_module('modules.process.service.composition').process_services()
    service = services.get_by_id(service_module.SERVICE_IDENTIFIER)
    if service is None:
        fail('the Label domain Read Labels service is not registered')
    raw = service.do(thing=current.header['content'], project=project)
    labels = tuple(label for line in raw.splitlines() if (label := Label.read(line)) is not None)
    if raw.strip() and len(labels) != len(raw.splitlines()):
        fail(f'plan Content {current.header["content"]} has a Label that cannot be resolved')
    return act_from_labels(labels)

def _flat_words(words: tuple[str, ...]) -> tuple[str, ...]:
    """Replace a leading legacy command path with its flat parser name, retaining extras."""
    if len(words) == 1 and '_' in words[0]:
        return words
    legacy = words[:2] if len(words) > 1 else ('Memar', words[0])
    class LegacyDetails:
        def Domain(self):
            return legacy[0]

        def Name(self):
            return legacy[1]

    return (call_name(LegacyDetails()), *words[2:])

def plan_project(task_id: str):
    return _storage.project_named(task_id)

def _mark_of(text: str) -> bytes:
    return hashlib.sha256(text.encode('utf-8')).digest()

def _stable_entries(composed: Composed, with_skill: bool, skill_relative: str) -> list[CompositionEntry]:
    entries: list[CompositionEntry] = []
    if with_skill:
        entries.append(CompositionEntry(AddressableEntity.of(skill_relative, ''), LAYER_STABLE, _mark_of(skill_relative)))
    for printed in composed.printed:
        entries.append(CompositionEntry(AddressableEntity.of(printed.path, printed.anchor), LAYER_STABLE, _mark_of(printed.hash)))
    return entries

class ContextCompose:

    def __init__(self, storage: _Storage | None=None, composition_store: CompositionStore | None=None, resolve: ResolveComposition | None=None, bind: BindTakeup | None=None, prefix_cache=None, durable_kv=None) -> None:
        self.storage = storage or _storage
        self.composition_store = composition_store or DEFAULT_STORE
        self.resolve = resolve or ResolveComposition(self.composition_store)
        self.bind = bind or BindTakeup(self.composition_store, self.resolve)
        self.prefix_cache = prefix_cache
        self.durable_kv = durable_kv

    def bind_and_resolve_entries(self, principal: str, version: CompositionVersion) -> tuple[OrderedComposition | None, TakeupBinding | None, str | None]:
        binding, err = self.bind.bind(principal, version, None, False)
        if err or binding is None:
            return (None, None, err)
        ordered, err = self.resolve.resolve(version)
        if err or ordered is None:
            return (None, binding, err)
        return (ordered, binding, None)

    def serialize_for(self, binding: TakeupBinding, body_of=None, include_session: bool=False) -> tuple[bytes, bytes, bytes, str | None]:
        serialize = SerializeForIntelligence(self.resolve, body_of=body_of, prefix_cache=self.prefix_cache, durable_kv=self.durable_kv)
        return serialize.serialize(binding, include_session=include_session)

    def compose(self, task_id: str, with_skill: bool=True) -> list[str]:
        store = self.storage
        if not store.is_task(task_id) or not store.has_plan(task_id):
            fail(f'no task to start in {task_id}: it has no plan on its timeline. Open it with `memar task_ensure --title T --parent ID {ProjectName.FLAG} {ProjectName.METAVAR}` (or `{ProjectPath.FLAG} {ProjectPath.METAVAR}`), ID the task handing it over, and post its plan with `memar conversation_post --kind plan` first')
        unmet = dependency_refusal(task_id, 'start')
        if unmet:
            fail(unmet)
        ensure_task(task_id)
        plan = store.plan_text(task_id)
        kind = act_of_plan_content(task_id, store.project_named(task_id))
        root = store.content_root()
        steps_text = _heading_part(plan, Steps.heading)
        composed = documents(root, _kinds(kind), step_documents(root, steps_text), store.project_named(task_id))
        proposed_rules = propose_startup_candidates(root, kind, steps_text)
        write_record(task_id, composed.printed)
        skill_relative = store.skill_relative()
        version = self.composition_store.put(OrderedComposition(_stable_entries(composed, with_skill, skill_relative)))
        ordered, _binding, err = self.bind_and_resolve_entries(task_id, version)
        if err or ordered is None:
            fail(err or 'ResolveComposition refused the takeup composition')
        expected = ([skill_relative] if with_skill else []) + [printed.path for printed in composed.printed]
        if [entry.locator.document for entry in ordered.entries] != expected:
            fail('ResolveComposition returned a different Stable order than Bind stored')
        passages = [_task_part(task_id), model_part(kind), marked_part('plan', plan), _folder_part(task_id), *([marked_part('skill', store.skill_text(root))] if with_skill else []), documents_bootstrap(kind, composed, proposed_rules=proposed_rules), marked_part('ending', ENDING)]
        return [passage + '\n' for passage in passages[:-1]] + passages[-1:]

def start_passages(task_id: str, with_skill: bool=True) -> list[str]:
    return ContextCompose().compose(task_id, with_skill)

def start_text(task_id: str, with_skill: bool=True) -> str:
    return ''.join(start_passages(task_id, with_skill))

def get_task_init_context(task_id: str, with_skill: bool=True, part: int=1, most: int | None=None, stdout=None) -> None:
    words = ['memar', _INIT_CALL, TaskId.FLAG, task_id, *([] if with_skill else ['--without-skill'])]
    passages = start_passages(task_id, with_skill)
    limit = bound(most, most_characters_preference(plan_project(task_id)))
    (sys.stdout if stdout is None else stdout).write(parted(passages, part, limit, next_command(words, most)))

SKILL_FILE = _storage.skill_relative()


def task_init_context(*, task_id: str, without_skill: bool = False, part: int = 1, most_characters: int | None = None, context=None) -> None:
    stdout = None if context is None else context.stdout
    get_task_init_context(task_id, not without_skill, part, most_characters, stdout)

declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(
        task_init_context,
        name=START_COMMAND,
        summary='print a task plan and bounded context index for an agent taking up a task',
        description=f"""For every agent that takes up a task: a sub-agent handed one, and the agent of a task after\n`ensure` opened its own. Print, in parts each opened by a line `=== NAME ===`, and in this\norder: the task's id, the model its Kind needs, its plan (latest content of kind plan), the\nfolder's listing, the Memar skill, a bounded index of governing documents (paths and\nheadings, without their bodies), the documents the plan's Steps name that the index does not\nhold, and how to end. Do not prefetch command help. At the step that uses a command, request\nits live help only if needed. Run this context request first, once, and read nothing else before\nacting on the plan. Load governing sections by searching for the subject of each step; do not\nfetch the complete kind-wide packet by default.\n\nA text too long for one tool output prints in ordered parts, each at most --most-characters\nlong: each part but the last ends with the exact command for the next (--part N), to run\nat once; read every part before acting. The same task prints the same parts, and each\npart says "part N of M of text H", H a hash of the whole text: a part naming another H\nis of another version of it.\n\nThe kinds a plan carries: {', '.join(act_titles())}.\n\nA task holds contents: its plan is its latest content of kind plan and its report its latest\nof kind report; a new plan or report is added with `memar conversation_post`, never written\nover. Read them with `memar git_show_task_records` (by kind). Facts change through task verbs\n(`{SET_STATUS_LINE}`, …).\n\nIt is `task_ensure --task-id ID` as well, so the role folders are there after it; it opens no new\ntask, and refuses an ID that has no plan on its timeline.""",
        help={'task_id': 'the task handed to you', 'without_skill': 'leave the Memar skill out, for an agent whose runtime already loaded it', 'part': 'print part N of a text too long for one output; each part names the command for the next', 'most_characters': 'the most characters one part holds; when not given, the preference of the project the plan names, else the default below the smallest output cut known among the runtimes in use'},
    ),
)
