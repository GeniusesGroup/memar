#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from importlib import import_module
from graphlib import CycleError, TopologicalSorter
from modules.identity.identifier.adopt import earlier_name
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.errors.value import Identifier_Error_InvalidBytes
from modules.identity.identifier.identifier import complete_bytes
from modules.management.task.edges.task.relation import PART_OF, HAS_PART, BLOCKED_BY, BLOCKS

_graph = import_module('modules-plugable.math.graph.graph')
_part = import_module('modules-plugable.management.task.services.write-part.write-part')
_block = import_module('modules-plugable.management.task.services.write-block.write-block')
_store = _graph
_volatile = import_module('modules.computer.memory.volatile.volatile')
_identifiers = import_module('modules-plugable.management.task.services.task_identifier')
_dependency = import_module('modules-plugable.management.task.services.dependency')
_header = import_module('modules.mind.language.text.services.header_text')

# LEGACY MIGRATION ONLY: the graph formerly used UUID5 relation identities.
# Remove this check only when their conversion and the full rescan have passed.
_EARLIER_RELATIONS = tuple(earlier_name('memar://modules-plugable/management/task/relation/' + name)
                           for name in ('parent', 'parent_of', 'depends_on', 'depends_for'))


def prepare_snapshot(task, data, *, resolve=None):
    """Resolve one earlier facts record for Compare; refuse ambiguous references."""
    def identity(name):
        try:
            return _identifiers.of_folder(name)
        except Identifier_Error_InvalidValue:
            if resolve is None:
                raise
            return complete_bytes(resolve(name))

    try:
        lines = data.decode('utf-8-sig').splitlines()
        relation_keys = [line.partition(':')[0].strip() for line in lines
                         if line and not line[0].isspace() and ':' in line]
        if any(relation_keys.count(key) > 1 for key in ('parent', 'depends_on')):
            raise ValueError(f'task {task!r} repeats a relation key')
        for line in lines:
            if line and not line[0].isspace():
                key, separator, value = line.partition(':')
                if separator and key.strip() in ('parent', 'depends_on') and value and value[0] != ' ':
                    raise ValueError(f'task {task!r} has a malformed {key.strip()} field')
        facts = _header.parse(lines) or {}
        task_id = identity(task)
        parent = (facts.get('parent') or '').strip()
        parents = (identity(parent),) if parent else ()
        references = _dependency.DependsOn.checked(facts.get('depends_on') or '')
        if any(ref.project for ref in references):
            raise ValueError('a cross-project dependency needs an explicitly resolved project')
        blockers = tuple(identity(ref.id) for ref in references)
        return task_id, parents, blockers
    except (Identifier_Error_InvalidValue, Identifier_Error_InvalidBytes, UnicodeDecodeError, KeyError, SystemExit) as problem:
        raise ValueError(f'task {task!r} has an unresolvable earlier identity or relation') from problem


def check_snapshot_cycles(snapshots):
    """Validate the complete resolved snapshot before writing any relation."""
    held = tuple(snapshots)
    vertices = [task for task, _, _ in held]
    if len(vertices) != len(set(vertices)):
        raise ValueError('the migration snapshot contains duplicate Task identities')
    for index, name in ((1, 'part_of'), (2, 'blocked_by')):
        edges = {item[0]: item[index] for item in held}
        try:
            tuple(TopologicalSorter(edges).static_order())
        except CycleError as problem:
            raise ValueError(f'the migration snapshot has a {name} cycle') from problem


def _prepare_records(records, *, resolve=None):
    """Prepare a stop-world source snapshot without hiding refused records."""
    snapshots, refused = [], []
    for task, data in records:
        try:
            snapshots.append(prepare_snapshot(task, data, resolve=resolve))
        except ValueError as problem:
            refused.append((task, str(problem)))
    if not refused:
        check_snapshot_cycles(snapshots)
    return tuple(snapshots), tuple(refused)


def _apply_snapshot(graph, snapshots, source_version, read_source_version, *, source_count, graph_quiet):
    """Simulate one verified stop-world snapshot; retry reads existing edges.

    The current Graph_Store is a legacy side runtime, not the core Graph
    realization. Only the volatile test medium is permitted until its owner
    supplies the core Graph implementation and migration boundary.
    """
    if not _volatile.is_volatile_graph(graph):
        raise ValueError('the legacy graph runtime is permitted for volatile simulation only')
    snapshots = tuple(snapshots)
    if len(snapshots) != source_count:
        raise ValueError('the migration snapshot is incomplete; every source task must be resolved')

    def unchanged():
        if not graph_quiet():
            raise ValueError('graph writers must remain stopped throughout Task migration')
        if read_source_version() != source_version:
            raise ValueError('the migration source changed; rescan it before writing')

    def checked(task, parents, blockers, apply):
        result = compare(graph, task, parents, blockers, apply)
        if not isinstance(result, tuple):
            raise ValueError(f'the graph refused Task relation migration: {result!r}')
        if any(result[index] for index in (1, 3, 4, 5)):
            raise ValueError('the graph differs from the Task relation snapshot')
        return result

    unchanged()
    check_snapshot_cycles(snapshots)
    for task, parents, blockers in snapshots:
        checked(task, parents, blockers, False)
    unchanged()
    written = 0
    for task, parents, blockers in snapshots:
        unchanged()
        result = checked(task, parents, blockers, True)
        written += len(result[0]) + len(result[2])
    unchanged()
    for task, parents, blockers in snapshots:
        result = checked(task, parents, blockers, False)
        if result[0] or result[2]:
            raise ValueError('the graph is missing a Task relation after migration')
    unchanged()
    return written


def compare(graph, task, parents, blockers, apply):
    parents, blockers = tuple(parents), tuple(blockers)
    if task in parents or task in blockers:
        return _store.Refused(_store.Refusal.MALFORMED, 'a Task cannot be part of or blocked by itself')
    for relation in _EARLIER_RELATIONS:
        earlier = graph.list_sides(_graph.Graph_ListSidesQuery(task, relation))
        if not isinstance(earlier, tuple):
            return earlier
        if earlier:
            return _store.Refused(_store.Refusal.MALFORMED, 'earlier Task relation identities remain; convert them before migration can be verified')
    current_parents = graph.list_sides(_graph.Graph_ListSidesQuery(task, PART_OF))
    if not isinstance(current_parents, tuple):
        return current_parents
    current_blockers = graph.list_sides(_graph.Graph_ListSidesQuery(task, BLOCKED_BY))
    if not isinstance(current_blockers, tuple):
        return current_blockers
    wanted_parents = tuple(dict.fromkeys(parents))
    wanted_blockers = tuple(dict.fromkeys(blockers))
    held_parents = tuple(side.To for side in current_parents)
    held_blockers = tuple(side.To for side in current_blockers)
    missing_parents = tuple(p for p in wanted_parents if p not in held_parents)
    extra_parents = _extras(held_parents, wanted_parents)
    missing_blockers = tuple(b for b in wanted_blockers if b not in held_blockers)
    extra_blockers = _extras(held_blockers, wanted_blockers)
    asymmetric_parents = _asymmetric(graph, task, held_parents, wanted_parents, HAS_PART)
    if not isinstance(asymmetric_parents, tuple):
        return asymmetric_parents
    asymmetric_blockers = _asymmetric(graph, task, held_blockers, wanted_blockers, BLOCKS)
    if not isinstance(asymmetric_blockers, tuple):
        return asymmetric_blockers
    if apply and not extra_parents and not extra_blockers and not asymmetric_parents and not asymmetric_blockers:
        if not _volatile.is_volatile_graph(graph):
            return _store.Refused(_store.Refusal.MALFORMED, 'the legacy graph runtime is permitted for volatile simulation only')
        for parent in missing_parents:
            result = _part.write(graph, task, parent)
            if not isinstance(result, bytes):
                return result
        for blocker in missing_blockers:
            result = _block.write(graph, blocker, task)
            if not isinstance(result, bytes):
                return result
    return missing_parents, extra_parents, missing_blockers, extra_blockers, asymmetric_parents, asymmetric_blockers


def _asymmetric(graph, task, held, wanted, reverse):
    mismatched = []
    for address in dict.fromkeys((*held, *wanted)):
        sides = graph.list_sides(_graph.Graph_ListSidesQuery(address, reverse))
        if not isinstance(sides, tuple):
            return sides
        if held.count(address) != sum(side.To == task for side in sides):
            mismatched.append(address)
    return tuple(mismatched)


def _extras(held, wanted):
    remaining = set(wanted)
    extras = []
    for address in held:
        if address in remaining:
            remaining.remove(address)
        else:
            extras.append(address)
    return tuple(extras)
