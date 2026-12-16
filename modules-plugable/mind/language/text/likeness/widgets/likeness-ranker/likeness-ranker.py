#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class Likeness_Ranker:

    def __init__(self, terms_from_text, sign, rank, counts=None) -> None:
        self._terms_from_text = terms_from_text
        self._sign = sign
        self._rank = rank
        self._counts = counts

    def rank_text(self, scope, text, store, excluded, limit, min_likeness=0.0):
        terms = self._terms_from_text.from_text(text)
        query = self._sign(terms, self._counts, scope)
        return self._rank.rank(scope, query, store, excluded, limit, min_likeness)

    def rank_holder(self, scope, holder, store, excluded, limit, min_likeness=0.0):
        excluded = set(excluded or ())
        excluded.add(holder)
        best = {}
        for signature in store.signatures_of(scope, holder):
            for other, likeness in self._rank.rank(scope, signature, store, excluded, limit, min_likeness):
                prior = best.get(other)
                if prior is None or likeness > prior:
                    best[other] = likeness
        ordered = sorted(best.items(), key=lambda item: (-item[1], item[0]))
        return ordered[: max(int(limit), 0)]
