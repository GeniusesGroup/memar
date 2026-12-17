#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

def do(source: str, languages, offset: int, limit: int, start: int = 0, end: int | None = None) -> dict:
    """Reconcile callable language recognizers, then page their Sign occurrences.

    The Python carrier uses code-point positions in the original immutable string.
    Each language exposes identifier and lexical(source, start, end, offset, limit).
    """
    if not isinstance(source, str):
        raise ValueError("source must be an immutable string")
    if end is None:
        end = len(source)
    if any(type(n) is not int for n in (offset, limit, start, end)):
        raise ValueError("positions and pagination must be integers")
    if offset < 0 or limit < 0 or not 0 <= start <= end <= len(source):
        raise ValueError("invalid source extent or pagination")

    languages = tuple(languages)
    identifiers = []
    for language in languages:
        identifier = getattr(language, "identifier", None)
        if identifier is None or identifier in identifiers or not callable(getattr(language, "lexical", None)):
            raise ValueError("language scope must contain distinct callable languages")
        identifiers.append(identifier)
    if not languages:
        raise ValueError("language scope is empty")

    claims = []
    for order, language in enumerate(languages):
        # A nonempty occurrence consumes at least one source character.
        result = language.lexical(source, start, end, 0, max(1, end - start))
        previous_end = start
        for occurrence in result["occurrences"]:
            a, b = occurrence["start"], occurrence["end"]
            if (type(a) is not int or type(b) is not int or
                    not previous_end <= a < b <= end or
                    occurrence["language"] != identifiers[order] or "sign" not in occurrence):
                raise ValueError("invalid language occurrence")
            claims.append((a, b, order, occurrence["sign"]))
            previous_end = b

    claims.sort(key=lambda c: (c[0], c[1], c[2]))
    accepted = []
    i = 0
    while i < len(claims):
        group = [claims[i]]
        boundary = claims[i][1]
        i += 1
        while i < len(claims) and claims[i][0] < boundary:
            group.append(claims[i])
            boundary = max(boundary, claims[i][1])
            i += 1
        first = group[0]
        if all((c[0], c[1], c[3]) == (first[0], first[1], first[3]) for c in group):
            chosen = min(group, key=lambda c: c[2])
            accepted.append({"start": chosen[0], "end": chosen[1],
                             "sign": chosen[3], "language": identifiers[chosen[2]]})

    total = len(accepted)
    stop = min(total, offset + limit)
    page = accepted[offset:stop] if limit else []
    unresolved = []
    if limit and not total and offset == 0 and start < end:
        unresolved.append({"start": start, "end": end})
    for index in range(offset, stop) if limit else ():
        occurrence = accepted[index]
        preceding = start if index == 0 else accepted[index - 1]["end"]
        if preceding < occurrence["start"]:
            unresolved.append({"start": preceding, "end": occurrence["start"]})
        if index == total - 1 and occurrence["end"] < end:
            unresolved.append({"start": occurrence["end"], "end": end})
    return {"source": source, "occurrences": page, "unresolved": unresolved, "total": total}
