# For license and copyright information please see the LEGAL file in the code repository

import re
import unittest
from pathlib import Path

BUDGET_SECONDS = 30
TIER = "unit"

_LIBRARY = re.compile(
    r"(?m)^\s*(import " + "uuid" + r"\b|from " + "uuid" + r"\b)|\b" + "uuid" + r"\.(?:UUID|uuid[1-8]|NAMESPACE_)\b"
)


class OneModule(unittest.TestCase):
    def test_only_the_adoption_of_earlier_bytes_imports_the_uuid_library(self):
        root = Path(__file__).resolve().parents[4]
        allowed = {
            (root / "modules" / "identity" / "identifier" / "adopt.py").resolve(),
            (root / "modules" / "identity" / "identifier" / "tests" / "adopt.py").resolve(),
        }
        found = []
        for path in root.rglob("*.py"):
            if any(part in {".git", "temp", "__pycache__"} for part in path.parts):
                continue
            if path.resolve() in allowed:
                continue
            if _LIBRARY.search(path.read_text(encoding="utf-8")):
                found.append(path.relative_to(root).as_posix())
        self.assertEqual(found, [])

    def test_thing_protocols_use_the_shared_identifier_without_a_wrapper(self):
        root = Path(__file__).resolve().parents[4]
        found = []
        for source in ("modules", "modules-plugable", "bundles"):
            for path in (root / source).rglob("*.kh"):
                if re.search(r"\bThing_Identifier\b", path.read_text(encoding="utf-8")):
                    found.append(path.relative_to(root).as_posix())
        self.assertEqual(found, [])
