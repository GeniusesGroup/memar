#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import unicodedata
_ARABIC_YEH = '\u064a'
_PERSIAN_YEH = '\u06cc'
_ARABIC_KAF = '\u0643'
_PERSIAN_KAF = '\u06a9'
_TATWEEL = '\u0640'
_ZWNJ = '\u200c'
_DIGIT_MAP = {ord('٠') + i: ord('0') + i for i in range(10)}
_DIGIT_MAP.update({ord('۰') + i: ord('0') + i for i in range(10)})

def fold(text: str) -> str:
    out: list[str] = []
    for ch in unicodedata.normalize('NFKC', text).translate(_DIGIT_MAP):
        if ch == _ZWNJ:
            out.append(' ')
            continue
        if ch == _TATWEEL:
            continue
        if unicodedata.category(ch) == 'Mn':
            continue
        if ch == _ARABIC_YEH:
            ch = _PERSIAN_YEH
        elif ch == _ARABIC_KAF:
            ch = _PERSIAN_KAF
        out.append(ch.casefold())
    return ''.join(out)
