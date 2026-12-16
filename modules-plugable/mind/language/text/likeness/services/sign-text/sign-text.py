#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import math

DEFAULT_KEEP = 64

def sign(terms, counts=None, scope=None, keep_limit: int=DEFAULT_KEEP) -> list[tuple[str, float]]:
    freq: dict[str, int] = {}
    for term in terms or ():
        title = term.surface
        freq[title] = freq.get(title, 0) + 1
    if not freq:
        return []
    n = 1
    if counts is not None and scope is not None:
        n = max(int(counts.text_count(scope)) + 1, 1)
    weighted: list[tuple[str, float]] = []
    for title, tf in freq.items():
        c = 1
        if counts is not None and scope is not None:
            prior = int(counts.frequency(scope, title))
            c = prior + 1
        rarity = math.log(1.0 + (n + 0.5) / (c + 0.5))
        weight = (1.0 + math.log(float(tf))) * rarity
        weighted.append((title, weight))
    weighted.sort(key=lambda item: (-item[1], item[0]))
    kept = weighted[: max(int(keep_limit), 0)]
    norm = math.sqrt(sum(w * w for _title, w in kept))
    if norm <= 0.0:
        return [(title, 0.0) for title, _w in kept]
    return [(title, w / norm) for title, w in kept]
