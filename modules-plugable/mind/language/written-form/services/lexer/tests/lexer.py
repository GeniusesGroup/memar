#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

BUDGET_SECONDS = 10
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("language_lexer", Path(__file__).resolve().parents[1] / "lexer.py")
lexer = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(lexer)


class Language:
    def __init__(self, identifier, matches):
        self.identifier = identifier
        self.matches = matches
        self.calls = []

    def lexical(self, source, start, end, offset, limit):
        self.calls.append((source, start, end, offset, limit))
        matches = [
            {"start": a, "end": b, "sign": sign, "language": self.identifier}
            for a, b, sign in self.matches if start <= a < b <= end
        ]
        return {"occurrences": matches[offset:offset + limit]}


class Lexer(unittest.TestCase):
    def test_pages_count_occurrences_and_attach_gaps(self):
        lang = Language("L", [(1, 2, "A"), (4, 5, "A")])
        source = "?A?!A?"
        first = lexer.do(source, [lang], 0, 1)
        second = lexer.do(source, [lang], 1, 1)
        last = lexer.do(source, [lang], 2, 1)
        self.assertEqual(first["total"], 2)
        self.assertEqual(first["occurrences"][0]["sign"], "A")
        self.assertEqual(first["unresolved"], [{"start": 0, "end": 1}])
        self.assertEqual(second["unresolved"], [{"start": 2, "end": 4}, {"start": 5, "end": 6}])
        self.assertEqual(last["occurrences"], [])
        self.assertEqual(last["unresolved"], [])

    def test_mixed_languages_and_original_coordinates(self):
        fa = Language("fa", [(2, 6, "سلام")])
        en = Language("en", [(7, 12, "world")])
        source = "xxسلام worldyy"
        result = lexer.do(source, [fa, en], 0, 10, start=2, end=12)
        self.assertEqual([x["language"] for x in result["occurrences"]], ["fa", "en"])
        self.assertEqual(result["unresolved"], [{"start": 6, "end": 7}])
        self.assertEqual(fa.calls[0][:3], (source, 2, 12))

    def test_conflicts_are_reconciled_before_paging(self):
        a = Language("a", [(0, 3, "abc"), (5, 6, "z")])
        b = Language("b", [(0, 1, "a"), (1, 4, "bcd")])
        result = lexer.do("abcd?z", [a, b], 0, 1)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["occurrences"][0]["sign"], "z")
        self.assertEqual(result["unresolved"], [{"start": 0, "end": 5}])

    def test_equal_claims_use_first_supplied_language(self):
        a = Language("a", [(0, 1, "S")])
        b = Language("b", [(0, 1, "S")])
        result = lexer.do("x", [b, a], 0, 1)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["occurrences"][0]["language"], "b")

    def test_unresolved_empty_and_zero_limit(self):
        lang = Language("L", [])
        self.assertEqual(lexer.do("???", [lang], 0, 1)["unresolved"], [{"start": 0, "end": 3}])
        self.assertEqual(lexer.do("???", [lang], 1, 1)["unresolved"], [])
        self.assertEqual(lexer.do("???", [lang], 0, 0)["unresolved"], [])
        self.assertEqual(lexer.do("", [lang], 0, 1)["total"], 0)

    def test_invalid_scope_and_bounds(self):
        lang = Language("L", [])
        for languages in ([], [lang, lang]):
            with self.assertRaises(ValueError):
                lexer.do("x", languages, 0, 1)
        for offset, limit, start, end in ((-1, 1, 0, 1), (0, -1, 0, 1), (0, 1, 1, 0), (0, 1, 0, 2)):
            with self.assertRaises(ValueError):
                lexer.do("x", [lang], offset, limit, start=start, end=end)

    def test_recognizer_failure_propagates(self):
        class Unsupported:
            identifier = "unsupported"

            def lexical(self, source, start, end, offset, limit):
                raise NotImplementedError("written recognition")

        with self.assertRaises(NotImplementedError):
            lexer.do("x", [Unsupported()], 0, 1)

    def test_invalid_recognizer_output_is_rejected(self):
        class Invalid:
            identifier = "L"

            def lexical(self, source, start, end, offset, limit):
                return {"occurrences": [{"start": 0, "end": 2, "sign": "S", "language": "L"}]}

        with self.assertRaises(ValueError):
            lexer.do("x", [Invalid()], 0, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
