#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from importlib import import_module
from pathlib import Path
from typing import Callable

from modules.identity.identifier.adopt import adopt_name
from modules.identity.identifier.spelling import parse, text
from modules.knowledge.label.primitive.label import Labels

VERSION = import_module("modules-plugable.management.task.widgets.migrate-content-labels.migration_state").MIGRATION_VERSION
DEFAULT_BATCH = 100
AUTHOR = "memar-migration"
_MIGRATION_ISSUED = datetime(2026, 11, 29, tzinfo=timezone.utc)


@dataclass(frozen=True)
class MigrationResult:
    more: bool
    state: dict
    differences: str = ""


def current_by_kind(contents) -> tuple:
    """The latest placed Content of each kind in one Task Timeline."""
    latest = {}
    for content in contents:
        kind = str(content.header.get("kind", ""))
        if kind and (kind not in latest or content.number > latest[kind].number):
            latest[kind] = content
    return tuple(latest[kind] for kind in sorted(latest))


def _imports():
    return {
        "services": import_module("modules.process.service.composition").process_services(),
        "timeline": import_module("modules.management.timeline.services.timeline_files"),
        "branch": import_module("modules-plugable.management.timeline.widgets.conversation.branch_timeline"),
        "conversation": import_module("modules-plugable.management.timeline.widgets.conversation.conversation"),
        "ids": import_module("modules-plugable.management.task.services.ids"),
        "task_id": import_module("modules-plugable.management.task.services.task_identifier"),
        "decoder": import_module("modules-plugable.management.task.widgets.migrate-content-labels.legacy_content_labels"),
        "state": import_module("modules-plugable.management.task.widgets.migrate-content-labels.migration_state"),
        "content_type": import_module("modules.knowledge.content.content_type"),
        "type_put": import_module("modules.math.type.services.put-type-is.put_type_is"),
        "act": import_module("modules-plugable.management.task.labels.acts.Act"),
        "declared": import_module("modules.knowledge.label.primitive.declared_label").DeclaredLabel,
        "label": import_module("modules.knowledge.label.primitive.label"),
        "supersedes": import_module("modules.identity.thing.services.put-supersedes.put_supersedes"),
        "graph": import_module("modules-plugable.math.graph.graph"),
        "store": import_module("modules.computer.memory.store.protocol.store"),
    }


def _service(registry, module, name):
    service = registry.get_by_id(getattr(module, "SERVICE_IDENTIFIER"))
    if service is None:
        raise RuntimeError(f"the registered {name} domain service is missing")
    return service


def _label_services(registry):
    read = import_module("modules-plugable.knowledge.label.services.read-labels-service.read_labels_service")
    attach = import_module("modules-plugable.knowledge.label.services.attach-label-service.attach_label_service")
    detach = import_module("modules-plugable.knowledge.label.services.detach-label-service.detach_label_service")
    return (
        _service(registry, read, "Label read"),
        _service(registry, attach, "Label attach"),
        _service(registry, detach, "Label detach"),
    )


def _is_act(label, declared, act_kind) -> bool:
    member = declared.of(label)
    return member is not None and act_kind in member.labels


def _union_labels(*groups):
    found = []
    seen = set()
    for group in groups:
        for label in group:
            if label.id not in seen:
                found.append(label)
                seen.add(label.id)
    return tuple(found)


def _stable_content_id(task: str, source: str, version: str) -> str:
    name = f"memar://task/{task}/content/{source}/{version}"
    return text(adopt_name(name, _MIGRATION_ISSUED))


class MigrationTimeline:
    """Task Timeline adapter that gives a replay the same Content identity."""

    def __init__(self, base, source: str, registry, project: Path, type_service, content_type) -> None:
        self.base = base
        self.source = source
        self.registry = registry
        self.project = project
        self.type_service = type_service
        self.content_type = content_type
        self.pending = base.pending
        self.timeline = base.timeline
        self.refs = base.refs

    def __getattr__(self, name):
        return getattr(self.base, name)

    def add_content(self, kind: str, text_value: str) -> str:
        content = _stable_content_id(self.timeline, self.source, VERSION)
        type_module = import_module("modules.math.type.services.put-type-is.put_type_is")
        response, error = self.type_service.Invoke(type_module.Put_Type_Is_Request(
            content, self.content_type.CONTENT_TYPE_IDENTIFIER, self.project,
        ))
        if error is not None:
            raise RuntimeError(f"Type Put Type_Is refused migration Content classification: {error}")
        if response is None:
            raise RuntimeError("Type Put Type_Is returned neither a response nor an error")
        policy_module = import_module(
            "modules-plugable.knowledge.label.widgets.ensure-allowed-label-kinds.ensure_allowed_label_kinds"
        )
        policy_service = _service(self.registry, policy_module, "Label policy")
        response, error = policy_service.Invoke(policy_module.Ensure_Allowed_Label_Kinds_Request(
            self.content_type.CONTENT_TYPE_IDENTIFIER, self.project,
        ))
        if error is not None:
            raise RuntimeError(f"Label policy setup refused migration Content: {error}")
        if response is None:
            raise RuntimeError("Label policy setup returned neither a response nor an error")
        self.pending[content] = (kind, text_value)
        return content

    def add_placement(self, timeline, content, kind, placer, placed_at, after, provenance=None):
        graph = _memory_graph(self.project)
        newer = parse(content)
        earlier = parse(self.source)
        relation = self.supersedes_module().SUPERSEDES
        sides = graph.list_sides(self.graph_module().Graph_ListSidesQuery(newer, relation))
        if isinstance(sides, (self.store_module().Refused, self.store_module().Unavailable)):
            raise RuntimeError(f"cannot read Content supersedes edge: {sides!r}")
        if sides:
            if sides[0].To != earlier:
                raise RuntimeError("deterministic migration Content already supersedes a different version")
        else:
            result = self.supersedes_module().put_supersedes(graph, newer, earlier)
            if isinstance(result, (self.store_module().Refused, self.store_module().Unavailable, self.store_module().Conflict)):
                raise RuntimeError(f"cannot record Content supersedes edge: {result!r}")
        return self.base.add_placement(timeline, content, kind, placer, placed_at, after, provenance)

    @staticmethod
    def graph_module():
        return import_module("modules-plugable.math.graph.graph")

    @staticmethod
    def store_module():
        return import_module("modules.computer.memory.store.protocol.store")

    @staticmethod
    def supersedes_module():
        return import_module("modules.identity.thing.services.put-supersedes.put_supersedes")


def _read_labels(service, thing: str, project: Path, label_module) -> tuple:
    return tuple(label_module.Labels.read(service.Invoke(thing=thing, project=project)))


def _migrate_task(project: Path, task: str, registry, deps) -> int:
    read_label, attach_label, detach_label = _label_services(registry)
    timeline = deps["timeline"]
    source_contents = timeline.read_contents(Path(task), project=project)
    latest = current_by_kind(source_contents)
    type_service = _service(registry, deps["type_put"], "Type")
    converted = 0
    for source in latest:
        old_id = str(source.header.get("content", "")).strip()
        if not old_id:
            continue
        legacy = deps["decoder"].labels_from_text(source.body)
        clean = deps["decoder"].clean_legacy_fields(source.body)
        existing = _read_labels(read_label, old_id, project, deps["label"])
        wanted = _union_labels(existing, legacy)
        if clean == source.body and {each.id for each in wanted} == {each.id for each in existing}:
            continue
        base = deps["conversation"].file_timeline(task, project=project)
        migration_timeline = MigrationTimeline(
            base, old_id, registry, project, type_service, deps["content_type"],
        )
        conversation = deps["conversation"].Conversation()
        resolve_exact = lambda label: label
        attach = lambda thing, label: attach_label.Invoke(thing=thing, word=str(label), project=project)
        detach = lambda thing, label: detach_label.Invoke(thing=thing, word=str(label), project=project)
        conversation.post(
            migration_timeline, migration_timeline, task, clean, source.header.get("kind", ""),
            AUTHOR, source.number, labels=wanted, resolve_label=resolve_exact,
            attach_label=attach, detach_label=detach,
            refs=(f"{task}:{source.number}",),
        )
        converted += 1

    task_thing = deps["task_id"].resolve_spelling(task)
    plan = timeline.latest_content(Path(task), "plan", project=project)
    if plan is None:
        return converted
    plan_id = str(plan.header.get("content", "")).strip()
    if not plan_id:
        return converted
    acts = tuple(label for label in _read_labels(read_label, task_thing, project, deps["label"])
                 if _is_act(label, deps["declared"], deps["act"].Label_Act))
    plan_labels = _read_labels(read_label, plan_id, project, deps["label"])
    missing = tuple(label for label in acts if label.id not in {held.id for held in plan_labels})
    for label in missing:
        attach_label.Invoke(thing=plan_id, word=str(label), project=project)
    actual = _read_labels(read_label, plan_id, project, deps["label"])
    if not {label.id for label in acts}.issubset({label.id for label in actual}):
        raise RuntimeError(f"Task Act labels did not reach current plan Content for {task}")
    for label in acts:
        detach_label.Invoke(thing=task_thing, word=str(label), project=project)
    remaining = _read_labels(read_label, task_thing, project, deps["label"])
    if any(label.id == act.id for act in acts for label in remaining):
        raise RuntimeError(f"Task Act labels remain on Task {task}")
    return converted


def _memory_graph(project: Path):
    memory = import_module("bundles.memar.services.memory.memory")
    record = import_module("modules-plugable.computer.memory.record.record")
    graph = memory.open_graph(project, record.Needs())
    if hasattr(graph, "reason") and hasattr(graph, "detail"):
        raise RuntimeError(f"Memory cannot open the project's bound Graph_Store: {graph.detail}")
    return graph


def _open(project: Path):
    return _memory_graph(project)


def advance(project: Path, batch: int=DEFAULT_BATCH, *, dependencies=None) -> MigrationResult:
    if batch < 1:
        raise ValueError("migration page size must be at least one")
    project = Path(project).resolve()
    deps = dependencies or _imports()
    graph = _open(project)
    state_store = deps["state"].MigrationStateStore(graph)
    state = state_store.read()
    if state["phase"] != "convert":
        return MigrationResult(False, state)
    page = deps["ids"].ids_page(limit=batch, after=state["cursor"], project=project)
    converted = 0
    for task in page.ids:
        done = _migrate_task(project, task, deps["services"], deps)
        converted += done
        state["cursor"] = task
        state["visited"] += 1
        state["converted"] += done
        state_store.write(state)
    if not page.next:
        state["phase"] = "verify"
        state["verify_cursor"] = ""
        state["graph_state"] = state_store.fingerprint()
        state_store.write(state)
    return MigrationResult(bool(page.next), state)


def verify(project: Path, batch: int=DEFAULT_BATCH, *, dependencies=None) -> MigrationResult:
    if batch < 1:
        raise ValueError("migration page size must be at least one")
    project = Path(project).resolve()
    deps = dependencies or _imports()
    graph = _open(project)
    state_store = deps["state"].MigrationStateStore(graph)
    state = state_store.read()
    if state["phase"] != "verify":
        return MigrationResult(False, state, "conversion has not drained")
    current_graph = state_store.fingerprint()
    if state["graph_state"] and current_graph != state["graph_state"]:
        state["graph_state"] = current_graph
        state["verify_cursor"] = ""
        state["verified"] = False
        state["accepted"] = False
        state_store.write(state)
        return MigrationResult(True, state, "Graph_Store changed; full verification restarted")
    page = deps["ids"].ids_page(limit=batch, after=state["verify_cursor"], project=project)
    differences = []
    timeline = deps["timeline"]
    read_label, _, _ = _label_services(deps["services"])
    for task in page.ids:
        contents = timeline.read_contents(Path(task), project=project)
        for content in current_by_kind(contents):
            try:
                legacy = deps["decoder"].labels_from_text(content.body)
            except Exception as problem:
                differences.append(f"{task} content {content.number}: {problem}")
                continue
            if legacy or deps["decoder"].clean_legacy_fields(content.body) != content.body:
                differences.append(f"{task} content {content.number} still has legacy Label front matter")
        task_thing = deps["task_id"].resolve_spelling(task)
        task_labels = _read_labels(read_label, task_thing, project, deps["label"])
        if any(_is_act(label, deps["declared"], deps["act"].Label_Act) for label in task_labels):
            differences.append(f"{task} still has an Act Label on its Task identifier")
        state["verify_cursor"] = task
    state_store.write(state)
    if differences:
        state["failures"] = "\n".join(differences)
        state["verified"] = False
        state_store.write(state)
        return MigrationResult(bool(page.next), state, state["failures"])
    if not page.next:
        if state_store.fingerprint() != state["graph_state"]:
            state["graph_state"] = state_store.fingerprint()
            state["verify_cursor"] = ""
            state_store.write(state)
            return MigrationResult(True, state, "Graph_Store changed; full verification restarted")
        state["verified"] = True
        state["failures"] = ""
        state["phase"] = "accept"
        state_store.write(state)
    return MigrationResult(bool(page.next), state)


def accept(project: Path, *, dependencies=None) -> MigrationResult:
    project = Path(project).resolve()
    deps = dependencies or _imports()
    graph = _open(project)
    state_store = deps["state"].MigrationStateStore(graph)
    state = state_store.read()
    if not state["verified"] or state["phase"] not in ("accept", "complete"):
        return MigrationResult(False, state, "full verification has not passed")
    read_label, _, _ = _label_services(deps["services"])
    page = deps["ids"].ids_page(limit=1, after="", project=project)
    for task in page.ids:
        plan = deps["timeline"].latest_content(Path(task), "plan", project=project)
        if plan is None:
            continue
        identifier = str(plan.header.get("content", "")).strip()
        if identifier:
            # This is the production Label read path used by ordinary Content readers.
            _read_labels(read_label, identifier, project, deps["label"])
    if state_store.fingerprint() != state["graph_state"]:
        state["verified"] = False
        state["accepted"] = False
        state["phase"] = "verify"
        state["verify_cursor"] = ""
        state["graph_state"] = state_store.fingerprint()
        state_store.write(state)
        return MigrationResult(False, state, "Graph_Store changed before targeted acceptance")
    state["accepted"] = True
    state["phase"] = "complete"
    state_store.write(state)
    return MigrationResult(False, state)


def register_services(services) -> None:
    # Task migration is driven by the isolated release worker, not exposed as a request verb.
    del services
