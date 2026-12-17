# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.value import IdentifierValue


def _identifier(value):
    if not isinstance(value, IdentifierValue):
        raise Identifier_Error_InvalidValue()
    value.equivalence(value)
    return value


class Language:
    """An immutable profile from complete, consistently captured relation sets."""

    __slots__ = ("_identifier", "_signs", "_conventions")

    def __init__(self, identifier, sign_relations, convention_relations):
        self._identifier = _identifier(identifier)

        def members(relations, target):
            result = []
            for relation in relations:
                owner = _identifier(relation.Get__Language_Identifier())
                if not self._identifier.equivalence(owner):
                    raise ValueError("relation belongs to another language")
                result.append(_identifier(target(relation)))
            return tuple(result)

        self._signs = members(sign_relations, lambda relation: relation.Get__Sign_Identifier())
        self._conventions = members(convention_relations, lambda relation: relation.GetConventionIdentifier())

    def Get__Language_Identifier(self):
        return self._identifier

    def HasSign(self, identifier):
        identifier = _identifier(identifier)
        return any(member.equivalence(identifier) for member in self._signs)

    def UsesConvention(self, identifier):
        identifier = _identifier(identifier)
        return any(member.equivalence(identifier) for member in self._conventions)
