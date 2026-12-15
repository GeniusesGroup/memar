#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
from pathlib import Path
import re
from typing import Callable, Iterable, Sequence

INTERIM_RULE_LIMIT = 24
WORD = re.compile(r'[a-z0-9][a-z0-9_-]*')
COMMAND = 'get-rules-for-subject'
NONE = 'no Rule candidate matched this subject; broaden the query or search with `memar text_find` and `memar text_search`'
WHY_LIMIT = 160
HEADER = 'Rule candidates for subject (Graph-governed Attention proposals first, then heuristic lexical supplements; up to 24):'


def _why_of_rule_file(root: Path, rel_path: str) -> tuple[str, str]:
    """Read only the first sentence under ## Why it exists (or ## The rule) for display."""
    p = root / rel_path
    if not p.is_file():
        return ('the-rule', '')
    try:
        text = p.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return ('the-rule', '')
    for heading, anchor in (('## Why it exists', 'why-it-exists'), ('## The rule', 'the-rule')):
        idx = text.find(heading)
        if idx == -1:
            continue
        after = text[idx + len(heading):].splitlines()[1:]
        para: list[str] = []
        for line in after:
            s = line.strip()
            if s.startswith('#'):
                break
            if s:
                para.append(s)
            elif para:
                break
        if para:
            flat = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', ' '.join(para))
            first = re.split(r'(?<=[.!?])\s', flat, maxsplit=1)[0]
            return (anchor, first)
    return ('the-rule', '')


class RuleDelivery:

    def __init__(
        self,
        find,
        titles: Callable[[], tuple[str, ...]],
        *,
        graph_proposer: Callable[[str, tuple[str, ...], int], Sequence] | None = None,
        root: Path | None = None,
    ) -> None:
        self._find = find
        self._titles = titles
        self._graph_proposer = graph_proposer
        self._root = Path(root) if root is not None else None

    def for_subject(self, subject: str) -> list:
        if not subject.strip():
            raise ValueError('subject')
        all_titles = tuple(self._titles())
        declared = {title.lower() for title in all_titles}
        topics: list[str] = []
        for word in WORD.findall(subject.lower()):
            if word in declared and word not in topics:
                topics.append(word)

        results: list = []
        seen_docs: set[str] = set()

        if self._graph_proposer is not None:
            _fr = import_module('modules.process.rule.services.find-rules.find_rules')
            RuleHit = _fr.RuleHit
            for cand in self._graph_proposer(subject, all_titles, INTERIM_RULE_LIMIT):
                doc = cand.identifier
                if doc in seen_docs:
                    continue
                seen_docs.add(doc)
                anchor, why = _why_of_rule_file(self._root, doc) if self._root is not None else ('the-rule', '')
                tag = f'[graph] {why}' if why else '[graph]'
                results.append(RuleHit(doc, anchor, tag))
                if len(results) >= INTERIM_RULE_LIMIT:
                    return results

        lexical_hits = self._find.Invoke(subject, topics, INTERIM_RULE_LIMIT)
        for hit in lexical_hits:
            if hit.document in seen_docs:
                continue
            seen_docs.add(hit.document)
            results.append(hit)
            if len(results) >= INTERIM_RULE_LIMIT:
                break
        return results


def text_of(hits) -> str:
    if not hits:
        return NONE
    return '\n'.join([HEADER] + [f'/{hit.document}#{hit.anchor} | {hit.why[:WHY_LIMIT]}' for hit in hits])


def rules_for_subject(subject: str) -> str:
    _fr = import_module('modules.process.rule.services.find-rules.find_rules')
    _ref = import_module('modules.knowledge.content.services.reference')
    _dl = import_module('modules.knowledge.label.primitive.declared_label')
    _rgi = import_module('modules-plugable.mind.attention.services.rule_graph_index.rule_graph_index')
    root = _ref.content_root()

    def _propose(subj: str, titles: tuple[str, ...], limit: int):
        page, _matched = _rgi.propose_rules_for_subject(
            root,
            subj,
            declared_labels=titles,
            limit=limit,
        )
        return page.candidates

    delivery = RuleDelivery(
        _fr.FindRules(root),
        lambda: tuple((label.title for label in _dl.DeclaredLabel.all_declared())),
        graph_proposer=_propose,
        root=root,
    )
    return text_of(delivery.for_subject(subject))


declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(
        rules_for_subject,
        name=COMMAND,
        summary='print governing Rule candidates for the subject of the step (Graph Attention + lexical supplement)',
        description="Print up to 24 candidate rules that bear on a subject, one line each: the rule's link, its section, and its Why. Evaluates Graph-backed Attention rules (Rule_Governs_Subject plus dynamically compiled Attention rules from Need_More_Material misses) first via propose_candidates_for_labels, then supplements with heuristic lexical ranking for free-text coverage. Call it with the precise subject of a step before acting, and open and follow the rules that govern the step. Writes nothing.",
        help={'subject': 'the subject of the step, in words'},
    ),
)
