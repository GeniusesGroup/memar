#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
TESTS = Path(__file__).resolve().parent
SCRIPTS = TESTS.parent.parent
CHECKOUT = TESTS.parents[4]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(1, str(CHECKOUT))
sys.dont_write_bytecode = True
from machine import windows_file_icon

BUDGET_SECONDS = 10
TIER = "Unit"
MAX_SUBPROCESSES = 0
WRITES_FILES = False
WAITS_ON_CLOCK = False
PROCESS = "register a file extension icon in the current user's Windows shell classes"

ICON = CHECKOUT / ".agents" / "vscode" / "extensions" / "khayyam-language" / "images" / "khayyam-file-icon.ico"

class Registry:
    HKEY_CURRENT_USER = object()
    KEY_QUERY_VALUE = 1
    KEY_SET_VALUE = 2
    REG_SZ = 1

    def __init__(self, value: str | None = None):
        self.value = value
        self.path = None
        self.writes: list[tuple[str, int, int, str]] = []

    def CreateKeyEx(self, root, path, reserved, access):
        self.path = path
        return self

    def QueryValueEx(self, key, name):
        if self.value is None:
            raise FileNotFoundError(name)
        return self.value, self.REG_SZ

    def SetValueEx(self, key, name, reserved, kind, value):
        self.writes.append((name, reserved, kind, value))
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

class WritesExtensionIcon(unittest.TestCase):
    def test_registers_the_extension_icon_and_notifies_shell(self):
        registry = Registry()
        notify = Mock()
        with patch.object(windows_file_icon, "winreg", registry), patch.object(windows_file_icon, "notify_shell", notify):
            changed = windows_file_icon.register_file_icon("kh", ICON.resolve().as_uri())

        self.assertTrue(changed)
        self.assertEqual(registry.path, r"Software\Classes\.kh\DefaultIcon")
        self.assertEqual(registry.writes, [("", 0, registry.REG_SZ, str(ICON.resolve()))])
        notify.assert_called_once_with()

    def test_repeated_registration_does_not_rewrite_or_notify(self):
        registry = Registry(str(ICON.resolve()))
        notify = Mock()
        with patch.object(windows_file_icon, "winreg", registry), patch.object(windows_file_icon, "notify_shell", notify):
            changed = windows_file_icon.register_file_icon("kh", ICON.resolve().as_uri())

        self.assertFalse(changed)
        self.assertEqual(registry.writes, [])
        notify.assert_not_called()

    def test_missing_icon_refuses_before_creating_a_registry_key(self):
        registry = Registry()
        notify = Mock()
        with patch.object(windows_file_icon, "winreg", registry), patch.object(windows_file_icon, "notify_shell", notify):
            with self.assertRaises(FileNotFoundError):
                windows_file_icon.register_file_icon("kh", ICON.with_name("missing.ico").resolve().as_uri())

        self.assertIsNone(registry.path)
        notify.assert_not_called()

    def test_unavailable_windows_registry_is_reported(self):
        with patch.object(windows_file_icon, "winreg", None):
            with self.assertRaisesRegex(OSError, "Windows registry access is unavailable"):
                windows_file_icon.register_file_icon("kh", ICON.resolve().as_uri())

if __name__ == "__main__":
    unittest.main()
