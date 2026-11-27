#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Tests for the MCP server's registration in agent apps, `bundles/memar/services/install/services/apps_mcp.py`.

    python bundles/memar/services/install/tests/apps_mcp.py

The subject is the registration the agent-app layer writes, per
[Test Naming](../../../../modules/process/test/rules/test-naming/test-naming.md); its defining
record is the owner's choice of user-level registration only, a
content of a task.

Nothing here writes to a real agent app: the home folder is a scratch folder, and the checkout the
command names is a stand-in.

What is pinned:

  RegistersOnce     In an app that is present, its user-level setting gets Memar's entry, which
                    starts the installed artifact with its MCP role; what else the setting held is kept; a
                    second run finds it current and writes nothing; an app that is absent gets
                    nothing.
  NamesTheResidentRelay
                    Agent apps register the shared resident HTTP endpoint and never launch a
                    Memar process per connection or call.
  DryRunWritesNone  A dry run prints each entry it would write and writes none.
  RefreshesStale    A JSON or TOML entry that still names Memar but with a stale command is
                    rewritten to the current one; JSON with comments and an unreadable setting
                    stay byte for byte as they were.
  WarnsStale        `warn_stale` names each setting whose Memar entry is not current, and nothing
                    when every one matches.
"""
from __future__ import annotations
import contextlib
import io
import json
import os
import sys
import time
import unittest
import unittest.mock
from pathlib import Path
BUDGET_SECONDS = 20
TESTS = Path(__file__).resolve().parent
TOP = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
SCRIPTS = TOP / 'bundles' / 'memar'
sys.path.insert(0, str(TOP))
sys.path.insert(0, str(SCRIPTS / 'services'))
sys.path.insert(1, str(SCRIPTS))
from importlib import import_module
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
remove_tree = _m_test_scratch.remove_tree
suite_scratch = _m_test_scratch.suite_scratch
sys.dont_write_bytecode = True
import bundles.memar.services.install.services.apps_mcp as layer

class Home(unittest.TestCase):

    def setUp(self) -> None:
        self.home = suite_scratch() / f'apps-mcp-{os.getpid()}-{time.time_ns()}'
        self.home.mkdir(parents=True)
        self.addCleanup(remove_tree, self.home)
        self.project = self.home / 'project'
        self.project.mkdir()
        self.release = '20261126T000000Z'
        self.release_folder = self.project / self.release
        self.release_folder.mkdir(parents=True)
        (self.release_folder / 'Memar.exe').touch()
        (self.project / 'current').write_text(self.release, encoding='utf-8')
        release = layer.import_module('bundles.memar.targets.python.release')
        resident = layer.import_module('bundles.memar.services.machine.resident')
        location = layer.import_module('machine.env_location')
        for patched in (unittest.mock.patch.object(Path, 'home', return_value=self.home), unittest.mock.patch.object(layer, 'resolve_memar_app', return_value=self.project), unittest.mock.patch.object(layer.mcp_endpoint, 'url', return_value='http://127.0.0.1:49371/mcp'), unittest.mock.patch.object(resident, 'state_of', return_value={'token': 'test-capability'}), unittest.mock.patch.object(resident, 'await_gateway', return_value=True), unittest.mock.patch.object(location, 'memar_app_value', return_value=str(self.project))):
            patched.start()
            self.addCleanup(patched.stop)

    def install(self, dry_run: bool=False) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            layer.into_apps(dry_run=dry_run)
        return out.getvalue()

class RegistersOnce(Home):

    def test_present_apps_get_the_entry_once_and_keep_the_rest(self):
        (self.home / '.claude').mkdir()
        (self.home / '.codex').mkdir()
        (self.home / '.claude.json').write_text('{"theme": "dark"}', encoding='utf-8')
        (self.home / '.codex' / 'config.toml').write_text('model = "x"\n', encoding='utf-8')
        self.install()
        claude = json.loads((self.home / '.claude.json').read_text(encoding='utf-8'))
        self.assertEqual(claude['theme'], 'dark')
        entry = claude['mcpServers']['memar']
        expected = {'type': 'http', 'url': 'http://127.0.0.1:49371/mcp', 'headers': {'Authorization': 'Bearer test-capability'}}
        self.assertEqual(entry, expected)
        toml = (self.home / '.codex' / 'config.toml').read_text(encoding='utf-8')
        self.assertTrue(toml.startswith('model = "x"\n'))
        self.assertEqual(toml.count('[mcp_servers.memar]'), 1)
        self.assertFalse((self.home / '.cursor').exists())
        again = self.install()
        self.assertEqual(again.count('already current'), 2)
        self.assertEqual((self.home / '.codex' / 'config.toml').read_text(encoding='utf-8'), toml)

    def test_codex_registration_uses_literal_strings_for_windows_paths(self):
        import tomllib
        command = {'url': 'http://127.0.0.1:49371/mcp', 'headers': {'Authorization': 'Bearer C:\\Memar'}}
        table = layer._toml_table(command)
        self.assertIn("Authorization' = 'Bearer C:\\Memar'", table)
        self.assertEqual(tomllib.loads(table)['mcp_servers']['memar'], {'url': command['url'], 'http_headers': command['headers']})

    def test_codex_registration_escapes_values_not_representable_as_literals(self):
        import tomllib
        command = {'url': 'http://127.0.0.1:49371/mcp', 'headers': {'Authorization': "O'Meara\nBearer"}}
        table = layer._toml_table(command)
        self.assertEqual(tomllib.loads(table)['mcp_servers']['memar'], {'url': command['url'], 'http_headers': command['headers']})

class NamesTheResidentRelay(Home):

    def test_server_command_is_the_shared_resident_endpoint(self):
        self.assertEqual(layer.server_command(), {'url': 'http://127.0.0.1:49371/mcp', 'headers': {'Authorization': 'Bearer test-capability'}})

    def test_server_command_does_not_select_an_executable(self):
        import shutil
        shutil.rmtree(self.release_folder)
        self.assertNotIn('command', layer.server_command())

    def test_server_command_uses_the_resident_capability_without_an_environment_token(self):
        import os
        with unittest.mock.patch.dict(os.environ, {'MEMAR_MCP_TOKEN': 'stale-environment-secret'}):
            command = layer.server_command()
            self.assertEqual(command['headers']['Authorization'], 'Bearer test-capability')

    def test_registration_removes_the_obsolete_user_token_without_changing_resident_environment(self):
        import os
        location = layer.import_module('machine.env_location')
        with unittest.mock.patch.dict(os.environ, {'MEMAR_MCP_TOKEN': 'obsolete'}):
            with unittest.mock.patch.object(location, 'remove_user_variable') as remove:
                self.install()
                self.assertEqual(os.environ.get('MEMAR_MCP_TOKEN'), 'obsolete')
                remove.assert_called_once_with('MEMAR_MCP_TOKEN')

    def test_the_registered_entry_names_the_release_artifact(self):
        (self.home / '.claude').mkdir()
        (self.home / '.claude.json').write_text('{}', encoding='utf-8')
        self.install()
        entry = json.loads((self.home / '.claude.json').read_text(encoding='utf-8'))['mcpServers']['memar']
        self.assertEqual(entry, {'type': 'http', **layer.server_command()})

class DryRunWritesNone(Home):

    def test_a_dry_run_prints_and_writes_nothing(self):
        (self.home / '.cursor').mkdir()
        out = self.install(dry_run=True)
        self.assertIn('dry-run: register the MCP server in', out)
        self.assertIn('"memar"', out)
        self.assertFalse((self.home / '.cursor' / 'mcp.json').exists())

class RefreshesStale(Home):

    def test_invalid_generated_toml_does_not_replace_the_setting(self):
        setting = self.home / 'config.toml'
        original = 'model = "x"\n\n[mcp_servers.memar]\nurl = "old"\nhttp_headers = {}\n'
        setting.write_text(original, encoding='utf-8')
        with unittest.mock.patch.object(layer, '_toml_table', return_value='[mcp_servers.memar]\nurl = "bad\\path"\nhttp_headers = {}\n'):
            layer.into_toml(setting, {'url': 'http://127.0.0.1:49371/mcp', 'headers': {}}, dry_run=False)
        self.assertEqual(setting.read_text(encoding='utf-8'), original)

    def test_replacing_toml_preserves_windows_backslashes(self):
        import tomllib
        setting = self.home / 'config.toml'
        setting.write_text('model = "x"\n\n[mcp_servers.memar]\nurl = "old"\nhttp_headers = {}\n', encoding='utf-8')
        command = {'url': 'http://127.0.0.1:49371/mcp', 'headers': {'Authorization': 'Bearer C:\\Memar'}}
        layer.into_toml(setting, command, dry_run=False)
        parsed = tomllib.loads(setting.read_text(encoding='utf-8'))
        self.assertEqual(parsed['model'], 'x')
        self.assertEqual(parsed['mcp_servers']['memar'], {'url': command['url'], 'http_headers': command['headers']})

    def test_stale_json_and_toml_are_rewritten_unreadable_left(self):
        opencode = self.home / '.config' / 'opencode'
        opencode.mkdir(parents=True)
        (opencode / 'opencode.jsonc').write_text('// mine\n{}\n', encoding='utf-8')
        (self.home / '.cursor').mkdir()
        (self.home / '.cursor' / 'mcp.json').write_text('{not json', encoding='utf-8')
        (self.home / '.codex').mkdir()
        differing = 'model = "x"\n\n[mcp_servers.memar]\nurl = "other"\nhttp_headers = {}\n'
        (self.home / '.codex' / 'config.toml').write_text(differing, encoding='utf-8')
        (self.home / '.claude').mkdir()
        (self.home / '.claude.json').write_text(json.dumps({'mcpServers': {'memar': {'command': 'old', 'args': []}}}), encoding='utf-8')
        out = self.install()
        self.assertIn('not registered', out)
        self.assertFalse((opencode / 'opencode.json').exists())
        self.assertEqual((self.home / '.cursor' / 'mcp.json').read_text(encoding='utf-8'), '{not json')
        toml = (self.home / '.codex' / 'config.toml').read_text(encoding='utf-8')
        self.assertTrue(toml.startswith('model = "x"\n'))
        self.assertIn('url = ', toml)
        self.assertNotIn('url = "other"', toml)
        claude = json.loads((self.home / '.claude.json').read_text(encoding='utf-8'))
        self.assertEqual(claude['mcpServers']['memar']['type'], 'http')

class WarnsStale(Home):

    def test_warn_stale_names_only_settings_that_differ(self):
        (self.home / '.cursor').mkdir()
        (self.home / '.cursor' / 'mcp.json').write_text(json.dumps({'mcpServers': {'memar': {'url': 'old'}}}), encoding='utf-8')
        (self.home / '.claude').mkdir()
        command = layer.server_command()
        _, _, entry = layer._claude(command)
        (self.home / '.claude.json').write_text(json.dumps({'mcpServers': {'memar': entry}}), encoding='utf-8')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            layer.warn_stale()
        text = out.getvalue()
        self.assertIn(str(self.home / '.cursor' / 'mcp.json'), text)
        self.assertNotIn('.claude.json', text)
        self.assertEqual(layer.stale_settings(), [self.home / '.cursor' / 'mcp.json'])

if __name__ == '__main__':
    unittest.main()
