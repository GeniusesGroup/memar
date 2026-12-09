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
