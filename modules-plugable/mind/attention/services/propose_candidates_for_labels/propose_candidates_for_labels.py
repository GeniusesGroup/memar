#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Mapping, Sequence, Set


class BooleanCombinator(str, Enum):
    """Realizes modules/math/boolean/primitive/{all,any,none}.kh."""

    ALL = 'all'
    ANY = 'any'
    NONE = 'none'


@dataclass(frozen=True)
class ProposedCandidate:
    """Realizes modules/mind/attention/services/propose-candidates-for-labels/protocol/proposed-candidate.kh."""

    identifier: str
    type_identifier: str


@dataclass(frozen=True)
class ConditionClause:
    """Realizes modules/mind/attention/protocol/condition-clause.kh."""

    clause_id: str
    combinator: BooleanCombinator


@dataclass(frozen=True)
class ProposalPage:
    """Paginated stateless output of Propose_Candidates_For_Labels."""

    candidates: tuple[ProposedCandidate, ...]
    next_cursor: str | None


@dataclass
class CandidateProposalGraph:
    """In-memory realization of the 6 Attention Graph Edges for mechanical proposal.

    Supports both human-authored declarations and dynamic system-driven edge additions
    during operation (including Compile_Attention_Rule_From_Miss).
    """

    clauses: dict[str, ConditionClause] = field(default_factory=dict)
    rule_requires_condition: dict[str, list[str]] = field(default_factory=dict)
    condition_requires_label: dict[str, list[str]] = field(default_factory=dict)
    condition_includes_condition: dict[str, list[str]] = field(default_factory=dict)
    rule_proposes_label: dict[str, list[str]] = field(default_factory=dict)
    rule_scopes_type: dict[str, list[str]] = field(default_factory=dict)
    rule_proposes_identifier: dict[str, list[ProposedCandidate]] = field(default_factory=dict)

    # Index of addressable entities by Label_Identifier -> set of (Identifier, Type_Identifier)
    label_index: dict[str, list[ProposedCandidate]] = field(default_factory=dict)

    def add_rule_requires_condition(self, rule_id: str, clause: ConditionClause) -> str:
        self.clauses[clause.clause_id] = clause
        self.rule_requires_condition.setdefault(rule_id, []).append(clause.clause_id)
        return clause.clause_id

    def add_condition_requires_label(self, clause_id: str, label_id: str) -> str:
        self.condition_requires_label.setdefault(clause_id, []).append(label_id)
        return clause_id

    def add_condition_includes_condition(
        self,
        parent_clause_id: str,
        child_clause: ConditionClause,
    ) -> str:
        if parent_clause_id == child_clause.clause_id:
            raise ValueError('Condition_Includes_Condition refuses self-cycle')
        self.clauses[child_clause.clause_id] = child_clause
        self.condition_includes_condition.setdefault(parent_clause_id, []).append(child_clause.clause_id)
        if self._has_cycle(parent_clause_id):
            self.condition_includes_condition[parent_clause_id].pop()
            raise ValueError('Condition_Includes_Condition refuses cycle')
        return parent_clause_id

    def add_rule_proposes_label(self, rule_id: str, label_id: str) -> str:
        self.rule_proposes_label.setdefault(rule_id, []).append(label_id)
        return rule_id

    def add_rule_scopes_type(self, rule_id: str, type_id: str) -> str:
        self.rule_scopes_type.setdefault(rule_id, []).append(type_id)
        return rule_id

    def add_rule_proposes_identifier(
        self,
        rule_id: str,
        identifier: str,
        type_identifier: str,
    ) -> str:
        self.rule_proposes_identifier.setdefault(rule_id, []).append(
            ProposedCandidate(identifier=identifier, type_identifier=type_identifier)
        )
        return rule_id

    def index_entity_label(self, label_id: str, identifier: str, type_identifier: str) -> None:
        self.label_index.setdefault(label_id, []).append(
            ProposedCandidate(identifier=identifier, type_identifier=type_identifier)
        )

    def _has_cycle(self, start_clause_id: str) -> bool:
        visiting: set[str] = set()
        visited: set[str] = set()

        def dfs(cid: str) -> bool:
            if cid in visiting:
                return True
            if cid in visited:
                return False
            visiting.add(cid)
            for child in self.condition_includes_condition.get(cid, ()):
                if dfs(child):
                    return True
            visiting.remove(cid)
            visited.add(cid)
            return False

        return dfs(start_clause_id)


def evaluate_clause(
    graph: CandidateProposalGraph,
    clause_id: str,
    present_labels: Set[str],
    _seen: Set[str] | None = None,
) -> bool:
    """Mechanically evaluate one Condition_Clause tree under All / Any / None."""
    seen = set() if _seen is None else set(_seen)
    if clause_id in seen:
        raise ValueError(f'Cycle detected at Condition_Clause {clause_id!r}')
    seen.add(clause_id)

    clause = graph.clauses.get(clause_id)
    if clause is None:
        return False

    results: list[bool] = []
    for label_id in graph.condition_requires_label.get(clause_id, ()):
        results.append(label_id in present_labels)
    for child_id in graph.condition_includes_condition.get(clause_id, ()):
        results.append(evaluate_clause(graph, child_id, present_labels, seen))

    if not results:
        return False
    if clause.combinator is BooleanCombinator.ALL:
        return all(results)
    if clause.combinator is BooleanCombinator.ANY:
        return any(results)
    if clause.combinator is BooleanCombinator.NONE:
        return not any(results)
    raise ValueError(f'Unknown BooleanCombinator: {clause.combinator!r}')


def propose_candidates_for_labels(
    graph: CandidateProposalGraph,
    input_labels: Iterable[str],
    *,
    cursor: str | None = None,
    limit: int = 50,
) -> ProposalPage:
    """Stateless mechanical candidate proposer feeding Decision_Making Yes/No before Reasoning.

    Reads no Content bodies and never forces inclusion.
    """
    if limit <= 0:
        raise ValueError('Pagination limit must be positive')

    present = frozenset(input_labels)
    seen_candidates: set[ProposedCandidate] = set()
    ordered: list[ProposedCandidate] = []

    for rule_id in sorted(graph.rule_requires_condition.keys()):
        root_clauses = graph.rule_requires_condition[rule_id]
        if not root_clauses:
            continue
        if not all(evaluate_clause(graph, cid, present) for cid in root_clauses):
            continue

        allowed_types = frozenset(graph.rule_scopes_type.get(rule_id, ()))

        for cand in graph.rule_proposes_identifier.get(rule_id, ()):
            if allowed_types and cand.type_identifier not in allowed_types:
                continue
            if cand not in seen_candidates:
                seen_candidates.add(cand)
                ordered.append(cand)

        for target_label in graph.rule_proposes_label.get(rule_id, ()):
            for cand in graph.label_index.get(target_label, ()):
                if allowed_types and cand.type_identifier not in allowed_types:
                    continue
                if cand not in seen_candidates:
                    seen_candidates.add(cand)
                    ordered.append(cand)

    ordered.sort(key=lambda c: (c.type_identifier, c.identifier))
    start = int(cursor) if cursor is not None else 0
    if start < 0 or start > len(ordered):
        raise ValueError(f'Invalid pagination cursor: {cursor!r}')

    page_items = tuple(ordered[start : start + limit])
    next_cursor = str(start + limit) if (start + limit) < len(ordered) else None
    return ProposalPage(candidates=page_items, next_cursor=next_cursor)


def compile_attention_rule_from_miss(
    graph: CandidateProposalGraph,
    *,
    rule_id: str,
    clause_id: str,
    input_labels: Sequence[str],
    resolved_identifiers: Sequence[ProposedCandidate],
) -> tuple[str, str]:
    """Non-parametric structural learning: compile a resolved Need_More_Material miss into Graph edges."""
    clause = ConditionClause(clause_id=clause_id, combinator=BooleanCombinator.ALL)
    graph.add_rule_requires_condition(rule_id, clause)
    for label_id in input_labels:
        graph.add_condition_requires_label(clause_id, label_id)
    for cand in resolved_identifiers:
        graph.add_rule_proposes_identifier(rule_id, cand.identifier, cand.type_identifier)
    return (rule_id, clause_id)


def _cli_propose_candidates_for_labels(
    *,
    label: tuple[str, ...] | None = None,
    subject: str = '',
    cursor: str | None = None,
    limit: int = 24,
) -> str:
    from importlib import import_module
    _ref = import_module('modules.knowledge.content.services.reference')
    _dl = import_module('modules.knowledge.label.primitive.declared_label')
    _rgi = import_module('modules-plugable.mind.attention.services.rule_graph_index.rule_graph_index')
    root = _ref.content_root()
    declared = tuple(lbl.title for lbl in _dl.DeclaredLabel.all_declared())
    graph, known = _rgi.build_rule_graph(root, declared_labels=declared)
    in_labels = [x.strip().lower() for x in (label or ()) if x and x.strip()]
    if subject.strip():
        for lbl in _rgi.extract_subject_labels(subject, known):
            if lbl not in in_labels:
                in_labels.append(lbl)
    if not in_labels:
        return 'no input labels matched the Attention Graph'
    page = propose_candidates_for_labels(graph, in_labels, cursor=cursor, limit=limit)
    if not page.candidates:
        return f'no candidates proposed for labels: {", ".join(in_labels)}'
    lines = [f'Proposed candidates ({len(page.candidates)}) for labels [{", ".join(in_labels)}]:']
    for cand in page.candidates:
        lines.append(f'{cand.type_identifier} | /{cand.identifier}')
    if page.next_cursor is not None:
        lines.append(f'next_cursor: {page.next_cursor}')
    return '\n'.join(lines)


def _cli_compile_rule_from_miss(
    *,
    rule_id: str,
    label: tuple[str, ...],
    propose: tuple[str, ...],
    type_identifier: str = 'rule',
) -> str:
    from importlib import import_module
    _ref = import_module('modules.knowledge.content.services.reference')
    _rgi = import_module('modules-plugable.mind.attention.services.rule_graph_index.rule_graph_index')
    root = _ref.content_root()
    resolved = [
        ProposedCandidate(identifier=item.lstrip('/'), type_identifier=type_identifier)
        for item in (propose or ())
        if item and item.strip()
    ]
    rec = _rgi.record_attention_rule_from_miss(
        _rgi.default_learned_rules_path(root),
        rule_id=rule_id,
        input_labels=tuple(label or ()),
        resolved_identifiers=resolved,
    )
    return (
        f"recorded Attention rule {rec['rule_id']} | labels={','.join(rec['input_labels'])} | "
        f"proposes={len(rec['resolved_identifiers'])}"
    )


def _declare_services():
    from importlib import import_module
    declare = import_module('modules.process.service.primitive.declaration').declare
    return (
        declare(
            _cli_propose_candidates_for_labels,
            name='propose-candidates-for-labels',
            summary='mechanically propose candidate identifiers from the Attention Graph for given labels or subject',
            description='Stateless mechanical Graph evaluator realizing Propose_Candidates_For_Labels (All/Any/None Condition_Clauses, Rule_Scopes_Type, Rule_Proposes_Identifier, and learned Attention rules). Reads no Content bodies and never forces inclusion; feeds Decision_Making Yes/No before Reasoning.',
            help={
                'label': 'an input label to evaluate against Attention Condition_Clauses (repeatable)',
                'subject': 'optional subject text whose known Graph labels are added to the input set',
                'cursor': 'optional pagination cursor returned by a previous call',
                'limit': 'maximum candidates per page (default: 24)',
            },
        ),
        declare(
            _cli_compile_rule_from_miss,
            name='compile-rule-from-miss',
            summary='compile a resolved Need_More_Material miss into a persistent Graph-backed Attention rule',
            description='Non-parametric structural learning (Compile_Attention_Rule_From_Miss): records a Condition_Clause (All over --label) proposing --propose identifiers so future runs surface the needed material mechanically without repeating the miss.',
            help={
                'rule_id': 'stable identifier for the learned Attention rule',
                'label': 'input label required by the rule Condition_Clause (repeatable)',
                'propose': 'target identifier or relative path proposed when all labels match (repeatable)',
                'type_identifier': 'Memar Type identifier for proposed targets (default: rule)',
            },
        ),
    )


DECLARATIONS = _declare_services()
