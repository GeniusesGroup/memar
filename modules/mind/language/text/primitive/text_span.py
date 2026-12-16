#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

class Text_Span:

    def __init__(self, start: int=0, end: int=0, decoded: bool=False) -> None:
        self._start = start
        self._end = end
        self._decoded = decoded

    def GetStart(self) -> int:
        return self._start

    def GetEnd(self) -> int:
        return self._end

    def IsDecoded(self) -> bool:
        return self._decoded


class Observer_Text_Span:

    def __init__(self) -> None:
        self._span = Text_Span()

    def GetSpan(self) -> Text_Span:
        return self._span
