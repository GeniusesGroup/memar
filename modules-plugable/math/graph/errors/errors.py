#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import enum
from modules.math.graph._entries import Refusal


class Raised(Exception):
    def __init__(self, reason: Refusal, detail: str='') -> None:
        super().__init__(reason.value, detail)
        self.reason = reason
        self.detail = detail

class Bad(enum.Enum):
    LAYOUT = 'BadLayout'
    LIMIT = 'BadLimit'
    REF = 'BadRef'
    PATTERN = 'BadPattern'
    EDGE = 'BadEdge'
    RELATION = 'BadRelation'
    SIDE = 'BadSide'
    FIELDS = 'BadFields'
    ORDER = 'BadOrder'

    def summary(self) -> str:
        return {Bad.LAYOUT: 'a layout that does not match the bound layout for the relation', Bad.LIMIT: 'a limit below one', Bad.REF: 'a side_ref that is not of the form or is not held', Bad.PATTERN: 'a pattern that is not of the form', Bad.EDGE: 'an edge that is not of the form', Bad.RELATION: 'a relation that is not a complete Type_Identifier', Bad.SIDE: 'a side that is not the Type_Identifier envelope', Bad.FIELDS: 'a Fields payload that is not valid for the selected operation', Bad.ORDER: 'an order by a field with no bound type registry, with a cursor, or with a type that does not declare an order'}[self]

class Graph_Error_Changed(Exception):
    pass


class Graph_Error_Refused(Exception):
    pass


class NotLayable(Raised, ValueError):

    def __init__(self, detail: str='') -> None:
        super().__init__(Refusal.MALFORMED, detail)

    def summary(self) -> str:
        return 'graph is laid over a sparse store of any address and value length'
