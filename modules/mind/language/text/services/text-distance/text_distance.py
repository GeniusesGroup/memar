#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

def distance(one: str, two: str) -> int:
    previous = list(range(len(two) + 1))
    for row, first in enumerate(one, 1):
        current = [row]
        for column, second in enumerate(two, 1):
            current.append(min(previous[column] + 1, current[column - 1] + 1, previous[column - 1] + (first != second)))
        previous = current
    return previous[-1]
