#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from typing import Iterable

def usage(ids: Iterable[str], label: str) -> int:
    return sum(1 for item in ids if item == label)
