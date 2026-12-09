#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Deterministic Graph index of Rule_Governs_Subject and learned Attention rules.

Populates a CandidateProposalGraph mechanically from:
1. Live `rules/<name>/<name>.md` documents under a content root (indexed by owning
   module/category path labels, rule slug tokens, and declared Labels found in headers).
2. Persisted non-parametric Attention rules compiled via Compile_Attention_Rule_From_Miss.

All candidate selection runs through `propose_candidates_for_labels` (All/Any/None
boolean clauses) without reading full rule bodies during proposal.
"""
from __future__ import annotations

from importlib import import_module
import json
from pathlib import Path
import re
from typing import Iterable, Sequence

_prop = import_module(
    'modules-plugable.mind.attention.services.propose_candidates_for_labels.propose_candidates_for_labels'
)
BooleanCombinator = _prop.BooleanCombinator
CandidateProposalGraph = _prop.CandidateProposalGraph
ConditionClause = _prop.ConditionClause
ProposedCandidate = _prop.ProposedCandidate
ProposalPage = _prop.ProposalPage
compile_attention_rule_from_miss = _prop.compile_attention_rule_from_miss
propose_candidates_for_labels = _prop.propose_candidates_for_labels

RULE_DOCUMENT = re.compile(r'(?:^|/)rules/([^/]+)/\1\.md$')
WORD = re.compile(r'[a-z0-9][a-z0-9_-]*')
STOP_SEGMENTS = frozenset({
    'modules',
    'modules-plugable',
    'bundles',
    'rules',
    'edges',
    'primitive',
    'tests',
    'the',
    'a',
    'an',
    'of',
    'to',
    'in',
    'for',
    'and',
    'or',
    'is',
    'by',
    'on',
    'at',
    'from',
    'with',
    'not',
    'no',
    'be',
    'are',
    'as',
    'its',
    'it',
})
RULE_TYPE_ID = 'rule'

_CACHE: dict[tuple[str, str, int, int, frozenset[str]], tuple[CandidateProposalGraph, frozenset[str]]] = {}


def default_learned_rules_path(root: Path) -> Path:
    return Path(root) / 'temp' / 'attention_learned_rules.json'


def _header_labels(text: str, declared: frozenset[str]) -> set[str]:
    found: set[str] = set()
    head = text.split('\n\n', 1)[0] if text.startswith('---') else '\n'.join(text.splitlines()[:8])
    for tok in WORD.findall(head.lower()):
        norm = tok.replace('-', '_')
        if tok in declared:
            found.add(tok)
        elif norm in declared:
            found.add(norm)
    return found


def _path_labels(rel_posix: str) -> set[str]:
    labels: set[str] = set()
    parts = rel_posix.split('/')
    # Module & category folders before `/rules/` plus the rule slug words
    for part in parts[:-1]:
        low = part.lower()
        if low in STOP_SEGMENTS:
            continue
        labels.add(low)
        for piece in re.split(r'[_-]+', low):
            if len(piece) >= 3 and piece not in STOP_SEGMENTS:
                labels.add(piece)
    return labels


def _load_learned_rules(learned_rules_path: Path | None) -> list[dict]:
    if learned_rules_path is None or not learned_rules_path.is_file():
        return []
    try:
        raw = json.loads(learned_rules_path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return []
    return raw if isinstance(raw, list) else []


def _rule_files_under(root: Path) -> list[tuple[str, Path]]:
    found: list[tuple[str, Path]] = []
    for base_name in ('modules', 'modules-plugable', 'bundles'):
        base = root / base_name
        if not base.is_dir():
            continue
        for path in base.rglob('*.md'):
            rel = path.relative_to(root).as_posix()
            if RULE_DOCUMENT.search(rel):
                found.append((rel, path))
    found.sort(key=lambda item: item[0])
    return found


def build_rule_graph(
    root: Path,
    *,
    learned_rules_path: Path | None = None,
    declared_labels: Iterable[str] = (),
) -> tuple[CandidateProposalGraph, frozenset[str]]:
    """Build (or return cached) CandidateProposalGraph over live rules + learned Attention rules."""
    root = Path(root).resolve()
    learned_path = (learned_rules_path if learned_rules_path is not None else default_learned_rules_path(root)).resolve()
    learned_mtime = learned_path.stat().st_mtime_ns if learned_path.is_file() else 0
    declared = frozenset(lbl.strip().lower() for lbl in declared_labels if lbl and lbl.strip())

    rule_files = _rule_files_under(root)
    cache_key = (str(root), str(learned_path), learned_mtime, len(rule_files), declared)
    cached = _CACHE.get(cache_key)
    if cached is not None:
        return cached

    graph = CandidateProposalGraph()
    known_labels: set[str] = set(declared)

    for rel, path in rule_files:
        try:
            head_text = path.read_text(encoding='utf-8', errors='replace')[:1024]
        except OSError:
            head_text = ''
        labels = _path_labels(rel) | _header_labels(head_text, declared)
        if not labels:
            continue
        known_labels.update(labels)
        rule_id = f'governs:{rel}'
        clause_id = f'clause:{rel}'
        graph.add_rule_requires_condition(
            rule_id,
            ConditionClause(clause_id=clause_id, combinator=BooleanCombinator.ANY),
        )
        for lbl in sorted(labels):
            graph.add_condition_requires_label(clause_id, lbl)
            graph.index_entity_label(lbl, rel, RULE_TYPE_ID)
        graph.add_rule_scopes_type(rule_id, RULE_TYPE_ID)
        graph.add_rule_proposes_identifier(rule_id, rel, RULE_TYPE_ID)

    for entry in _load_learned_rules(learned_path):
        rule_id = str(entry.get('rule_id', '')).strip()
        clause_id = str(entry.get('clause_id', '')).strip() or f'clause:{rule_id}'
        in_labels = [str(x).strip().lower() for x in entry.get('input_labels', ()) if str(x).strip()]
        targets = entry.get('resolved_identifiers', ())
        if not rule_id or not in_labels or not targets:
            continue
        known_labels.update(in_labels)
        resolved = [
            ProposedCandidate(
                identifier=str(item['identifier']),
                type_identifier=str(item.get('type_identifier', RULE_TYPE_ID)),
            )
            for item in targets
            if isinstance(item, dict) and item.get('identifier')
        ]
        if resolved:
            compile_attention_rule_from_miss(
                graph,
                rule_id=rule_id,
                clause_id=clause_id,
                input_labels=in_labels,
                resolved_identifiers=resolved,
            )

    result = (graph, frozenset(known_labels))
    _CACHE[cache_key] = result
    return result


def extract_subject_labels(subject: str, known_labels: Iterable[str]) -> tuple[str, ...]:
    """Extract normalized labels from a free-text subject that match known Graph labels."""
    known = frozenset(lbl.lower() for lbl in known_labels)
    found: list[str] = []
    seen: set[str] = set()
    for word in WORD.findall(subject.lower()):
        for candidate in (word, word.replace('-', '_'), word.replace('_', '-')):
            if candidate in known and candidate not in seen and candidate not in STOP_SEGMENTS:
                seen.add(candidate)
                found.append(candidate)
    return tuple(found)


def propose_rules_for_subject(
    root: Path,
    subject: str,
    *,
    declared_labels: Iterable[str] = (),
    learned_rules_path: Path | None = None,
    limit: int = 24,
) -> tuple[ProposalPage, tuple[str, ...]]:
    """Mechanically propose candidate Rule identifiers for SUBJECT using Graph Attention rules.

    Orders Graph-proposed candidates deterministically by:
    1. Learned multi-label Attention rules (`Compile_Attention_Rule_From_Miss`, All-clause hits) first,
    2. Higher matched-label specificity count (how many subject labels govern that rule),
    3. Stable `(type_identifier, identifier)` lexical order.
    """
    graph, known = build_rule_graph(
        root,
        learned_rules_path=learned_rules_path,
        declared_labels=declared_labels,
    )
    matched_labels = extract_subject_labels(subject, known)
    if not matched_labels:
        return (ProposalPage(candidates=(), next_cursor=None), ())
    # Evaluate full set of matching Graph candidates, then rank by deterministic specificity
    full_page = propose_candidates_for_labels(graph, matched_labels, limit=10000)
    matched_set = frozenset(matched_labels)

    learned_hits: set[str] = set()
    for rule_id, clause_ids in graph.rule_requires_condition.items():
        if rule_id.startswith('governs:'):
            continue
        if all(_prop.evaluate_clause(graph, cid, matched_set) for cid in clause_ids):
            for cand in graph.rule_proposes_identifier.get(rule_id, ()):
                learned_hits.add(cand.identifier)

    def _specificity(cand: ProposedCandidate) -> tuple[int, int, str, str]:
        is_learned = 0 if cand.identifier in learned_hits else 1
        rule_clause = f'clause:{cand.identifier}'
        rule_labels = frozenset(graph.condition_requires_label.get(rule_clause, ()))
        overlap = len(matched_set & rule_labels)
        return (is_learned, -overlap, cand.type_identifier, cand.identifier)

    # Group by (is_learned, -overlap); within single-label ties, round-robin across
    # matched subject labels so one large module never starves other matched domains.
    ranked_raw = sorted(full_page.candidates, key=_specificity)
    ranked: list[ProposedCandidate] = []
    seen_ids: set[str] = set()

    # 1. Learned rules and multi-label overlaps (overlap >= 2) go strictly first
    single_tier: list[ProposedCandidate] = []
    for cand in ranked_raw:
        is_learned, neg_overlap, _, _ = _specificity(cand)
        if is_learned == 0 or neg_overlap <= -2:
            ranked.append(cand)
            seen_ids.add(cand.identifier)
        else:
            single_tier.append(cand)

    # 2. Balanced deterministic round-robin across matched subject labels for overlap == 1
    buckets: dict[str, list[ProposedCandidate]] = {lbl: [] for lbl in matched_labels}
    leftovers: list[ProposedCandidate] = []
    for cand in single_tier:
        rule_labels = frozenset(graph.condition_requires_label.get(f'clause:{cand.identifier}', ()))
        placed = False
        for lbl in matched_labels:
            if lbl in rule_labels:
                buckets[lbl].append(cand)
                placed = True
                break
        if not placed:
            leftovers.append(cand)

    while True:
        progressed = False
        for lbl in matched_labels:
            b = buckets[lbl]
            while b:
                cand = b.pop(0)
                if cand.identifier not in seen_ids:
                    seen_ids.add(cand.identifier)
                    ranked.append(cand)
                    progressed = True
                    break
        if not progressed:
            break
    for cand in leftovers:
        if cand.identifier not in seen_ids:
            seen_ids.add(cand.identifier)
            ranked.append(cand)

    page_items = tuple(ranked[:limit])
    next_cursor = str(limit) if len(ranked) > limit else None
    return (ProposalPage(candidates=page_items, next_cursor=next_cursor), matched_labels)


def record_attention_rule_from_miss(
    learned_rules_path: Path,
    *,
    rule_id: str,
    input_labels: Sequence[str],
    resolved_identifiers: Sequence[ProposedCandidate],
) -> dict:
    """Persist a resolved Need_More_Material miss as a Graph-backed Attention rule."""
    if not rule_id.strip():
        raise ValueError('rule_id must be non-empty')
    norm_labels = sorted({lbl.strip().lower() for lbl in input_labels if lbl and lbl.strip()})
    if not norm_labels:
        raise ValueError('input_labels must contain at least one label')
    if not resolved_identifiers:
        raise ValueError('resolved_identifiers must contain at least one candidate')

    learned_rules_path = Path(learned_rules_path)
    existing = [e for e in _load_learned_rules(learned_rules_path) if e.get('rule_id') != rule_id]
    record = {
        'rule_id': rule_id,
        'clause_id': f'clause:{rule_id}',
        'input_labels': norm_labels,
        'resolved_identifiers': [
            {'identifier': c.identifier, 'type_identifier': c.type_identifier}
            for c in resolved_identifiers
        ],
    }
    existing.append(record)
    learned_rules_path.parent.mkdir(parents=True, exist_ok=True)
    learned_rules_path.write_text(json.dumps(existing, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    _CACHE.clear()
    return record
