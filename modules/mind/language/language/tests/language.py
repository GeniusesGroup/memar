#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from pathlib import Path
import sys
import unittest

TIER = "unit"
BUDGET_SECONDS = 10
sys.dont_write_bytecode = True
ROOT = next(p for p in Path(__file__).resolve().parents
            if (p / "modules/identity/identifier/value.py").is_file())
sys.path.insert(0, str(ROOT))

from modules.identity.identifier.value import IdentifierValue
from modules.identity.identifier.errors.invalid_value import Identifier_Error_InvalidValue
from modules.identity.identifier.errors.not_initialized import Identifier_Error_NotInitialized
from modules.mind.language.language.language import Language


class Time:
    def parts_in_epoch(self, reference):
        return 0, 0, None


def identifier(value=None):
    result = IdentifierValue(lambda: 0, lambda coordinate: Time(), None)
    if value is not None:
        result.load(value)
    return result


class SignRelation:
    def __init__(self, language, sign):
        self.language = language
        self.sign = sign

    def Get__Language_Identifier(self):
        return self.language

    def Get__Sign_Identifier(self):
        return self.sign


class ConventionRelation:
    def __init__(self, language, convention):
        self.language = language
        self.convention = convention

    def Get__Language_Identifier(self):
        return self.language

    def GetConventionIdentifier(self):
        return self.convention


class LanguageMembership(unittest.TestCase):
    def test_membership_uses_domain_identity_and_complete_relations(self):
        language = identifier(1)
        signs = [SignRelation(identifier(1), identifier(2))]
        conventions = [ConventionRelation(identifier(1), identifier(3))]
        profile = Language(language, signs, conventions)
        signs.clear()
        conventions.clear()
        self.assertTrue(profile.Get__Language_Identifier().equivalence(identifier(1)))
        self.assertTrue(profile.HasSign(identifier(2)))
        self.assertFalse(profile.HasSign(identifier(3)))
        self.assertTrue(profile.UsesConvention(identifier(3)))
        self.assertFalse(profile.UsesConvention(identifier(2)))

    def test_foreign_relations_are_refused(self):
        with self.assertRaises(ValueError):
            Language(identifier(1), [SignRelation(identifier(9), identifier(2))], [])
        with self.assertRaises(ValueError):
            Language(identifier(1), [], [ConventionRelation(identifier(9), identifier(3))])

    def test_uninitialized_identity_is_never_an_absent_member(self):
        profile = Language(identifier(1), [], [])
        with self.assertRaises(Identifier_Error_NotInitialized):
            profile.HasSign(identifier())
        with self.assertRaises(Identifier_Error_NotInitialized):
            profile.UsesConvention(identifier())
        with self.assertRaises(Identifier_Error_NotInitialized):
            Language(identifier(), [], [])

    def test_invalid_values_and_uninitialized_targets_are_refused(self):
        profile = Language(identifier(1), [], [])
        for query in (profile.HasSign, profile.UsesConvention):
            with self.assertRaises(Identifier_Error_InvalidValue):
                query(None)
        with self.assertRaises(Identifier_Error_NotInitialized):
            Language(identifier(1), [SignRelation(identifier(1), identifier())], [])
        with self.assertRaises(Identifier_Error_NotInitialized):
            Language(identifier(1), [], [ConventionRelation(identifier(1), identifier())])

    def test_repeated_relations_do_not_change_membership(self):
        profile = Language(identifier(1), [
            SignRelation(identifier(1), identifier(2)),
            SignRelation(identifier(1), identifier(2)),
        ], [])
        self.assertTrue(profile.HasSign(identifier(2)))
        self.assertFalse(profile.HasSign(identifier(4)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
