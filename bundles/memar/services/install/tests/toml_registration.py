#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
import contextlib
import io
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

from bundles.memar.services.install.services import apps_mcp


class CodexToml(unittest.TestCase):
    def test_windows_path_survives_replacement(self):
        with tempfile.TemporaryDirectory() as temporary:
            setting = Path(temporary) / 'config.toml'
            setting.write_text('model = "x"\n[mcp_servers.memar]\ncommand = "old"\nargs = []\n', encoding='utf-8')
            command = [r'C:\Users\Omid\Memar\memar.cmd', 'mcp serve']
            with contextlib.redirect_stdout(io.StringIO()):
                apps_mcp.into_toml(setting, command, dry_run=False)
            parsed = tomllib.loads(setting.read_text(encoding='utf-8'))
            self.assertEqual(parsed['model'], 'x')
            self.assertEqual(parsed['mcp_servers']['memar'], {'command': command[0], 'args': command[1:]})

    def test_invalid_replacement_keeps_the_original(self):
        with tempfile.TemporaryDirectory() as temporary:
            setting = Path(temporary) / 'config.toml'
            original = '[mcp_servers.memar]\ncommand = "old"\nargs = []\n'
            setting.write_text(original, encoding='utf-8')
            with patch.object(apps_mcp, '_toml_table', return_value='[mcp_servers.memar]\ncommand = "bad\\path"\n'):
                with contextlib.redirect_stdout(io.StringIO()):
                    apps_mcp.into_toml(setting, ['new'], dry_run=False)
            self.assertEqual(setting.read_text(encoding='utf-8'), original)


if __name__ == '__main__':
    unittest.main()
