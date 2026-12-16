#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module
from modules.process.service.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

NoTerms = import_module(
    'modules-plugable.mind.language.text.likeness.widgets.terms-from-text.terms-from-text'
).NoTerms


class Term_Overlap_Score:
    """Score by the fraction of distinct query Terms present in each Text."""

    def __init__(self, terms_from_text) -> None:
        self._terms_from_text = terms_from_text

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, scope, text, preds, store, excluded, limit: int):
        if limit <= 0:
            return []
        try:
            query = {term.id: term for term in self._terms_from_text.from_text(text)}
        except NoTerms:
            return []
        excluded = set(excluded or ())
        counts = {}
        for term in query.values():
            for position in range(store.get_term_posting_count(scope, term)):
                text_id, holder = store.get_term_posting_at(scope, term, position)
                if holder not in excluded:
                    key = (holder, text_id)
                    counts[key] = counts.get(key, 0) + 1
        best = {}
        for (holder, text_id), shared in counts.items():
            if not store.entry_matches_preds(scope, holder, text_id, preds):
                continue
            score = shared / float(len(query))
            prior = best.get(holder)
            if prior is None or score > prior[0] or (score == prior[0] and str(text_id) < str(prior[1])):
                best[holder] = (score, text_id)
        ordered = sorted(best.items(), key=lambda item: (-item[1][0], item[0]))
        return [{'holder': holder, 'id': text_id, 'score': score} for holder, (score, text_id) in ordered[:limit]]
