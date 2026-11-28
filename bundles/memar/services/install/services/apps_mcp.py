#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
import json
import re
import sys
from pathlib import Path
from machine import mcp_endpoint
from machine.env_location import URI_Path, application_location
_m_fs_storage = import_module('bundles.memar_adaptor.fs.services.storage')
Host_Path = _m_fs_storage.Host_Path
host_path_at = _m_fs_storage.host_path_at
Storage_Directory = _m_fs_storage.Storage_Directory
SERVER_NAME = 'memar'
REFRESH = 'memar memar_update --apply'

def server_command() -> dict:
    """Return the shared resident HTTP endpoint; agent apps start no Memar process."""
    root = application_location(URI_Path(''))  # Validate the configured installed root before registering its service.
    resident = import_module('bundles.memar.services.machine.resident')
    state = resident.state_of(root)
    if not state or not state.get('token'):
        raise RuntimeError('the Memar resident gateway has no published capability')
    return {'url': mcp_endpoint.url(), 'headers': {'Authorization': f"Bearer {state['token']}"}}

def _claude(command):
    return (host_path_at(Host_Path(Path.home()), URI_Path('.claude.json')), ('mcpServers',), {'type': 'http', **command})

def _cursor(command):
    return (host_path_at(Host_Path(Path.home()), URI_Path('.cursor/mcp.json')), ('mcpServers',), command)

def _opencode(command):
    return (host_path_at(Host_Path(Path.home()), URI_Path('.config/opencode/opencode.json')), ('mcp', 'servers'),
            {'type': 'remote', 'url': command['url'], 'headers': command['headers'], 'oauth': False})
JSON_APPS = {'claude': (lambda: host_path_at(Host_Path(Path.home()), URI_Path('.claude')), _claude), 'cursor': (lambda: host_path_at(Host_Path(Path.home()), URI_Path('.cursor')), _cursor), 'opencode': (lambda: host_path_at(Host_Path(Path.home()), URI_Path('.config/opencode')), _opencode)}
CODEX_SETTING = URI_Path('config.toml')
CODEX_TABLE = f'mcp_servers.{SERVER_NAME}'
_TOML_TABLE = re.compile(rf'(?m)^\[{re.escape(CODEX_TABLE)}\]\r?\n(?:(?!^\[).*\r?\n?)*')

def codex_dir() -> Host_Path:
    """The folder that says Codex is installed; it keeps its setting as TOML."""
    return host_path_at(Host_Path(Path.home()), URI_Path('.codex'))

def _show(dry_run: bool, setting: Host_Path, text: str) -> None:
    verb = 'dry-run: register the MCP server in' if dry_run else 'registered the MCP server in'
    print(f'{verb} {setting}:')
    safe = re.sub(r'(?i)(Bearer\s+)[^\'"\s,}]+', r'\1<redacted>', text)
    for line in safe.splitlines():
        print(f'    {line}')

def _read_setting(setting: Host_Path) -> str | None:
    """Read a user setting through the shared filesystem adapter; None means absent."""
    try:
        return _m_fs_storage.Storage_File(setting).get_file_data().decode('utf-8')
    except FileNotFoundError:
        return None

def _replace_setting(setting: Host_Path, text: str) -> None:
    _m_fs_storage.Storage_File(setting).replace_bytes(text.encode('utf-8'))

def _append_setting(setting: Host_Path, text: str) -> None:
    _m_fs_storage.Storage_File(setting).append_bytes(text.encode('utf-8'))

def _toml_table(command: dict) -> str:
    def string(value: str) -> str:
        # Literal strings preserve Windows paths without TOML interpreting their
        # backslashes as escapes. Fall back to a basic string when a literal
        # cannot represent the value (an apostrophe or a control character).
        if "'" not in value and not any(ord(char) < 0x20 or ord(char) == 0x7f for char in value):
            return f"'{value}'"
        escaped = []
        for char in value:
            code = ord(char)
            if char == '\\':
                escaped.append('\\\\')
            elif char == '"':
                escaped.append('\\"')
            elif char == '\b':
                escaped.append('\\b')
            elif char == '\t':
                escaped.append('\\t')
            elif char == '\n':
                escaped.append('\\n')
            elif char == '\f':
                escaped.append('\\f')
            elif char == '\r':
                escaped.append('\\r')
            elif code < 0x20 or code == 0x7f:
                escaped.append(f'\\u{code:04X}')
            else:
                escaped.append(char)
        return '"' + ''.join(escaped) + '"'

    headers = ', '.join(f'{string(key)} = {string(value)}' for key, value in command.get('headers', {}).items())
    return (f'[{CODEX_TABLE}]\nurl = {string(command["url"])}\n'
            f'http_headers = {{{headers}}}\n')

def _replace_toml_table(text: str, table: str) -> str:
    """Replace Memar's table in TEXT with TABLE, keeping every other byte."""
    if not _TOML_TABLE.search(text):
        return text
    newline = '\r\n' if '\r\n' in text else '\n'
    replacement = table.rstrip('\r\n').replace('\n', newline) + newline
    return _TOML_TABLE.sub(lambda _match: replacement, text, count=1)

def into_json(setting: Host_Path, keys: tuple[str, ...], entry: dict, *, dry_run: bool) -> None:
    """Set ENTRY under KEYS and the server's name in the JSON file SETTING, leaving the rest as it was read."""
    try:
        current = _read_setting(setting)
    except (OSError, ValueError) as unread:
        print(f'not registered: {setting} could not be read as JSON ({unread}); left as it is')
        return
    jsonc = host_path_at(Host_Path(setting.parent), URI_Path(setting.stem + '.jsonc'))
    if current is None and _m_fs_storage.Storage_File(jsonc).exists():
        print(f"not registered: {jsonc} is JSON with comments, which this does not rewrite; add under")
        shown_entry = dict(entry)
        headers = shown_entry.get('headers')
        if isinstance(headers, dict) and headers.get('Authorization', '').startswith('Bearer '):
            shown_entry['headers'] = {**headers, 'Authorization': 'Bearer <redacted>'}
        print(f"    {'.'.join(keys)}.{SERVER_NAME}: {json.dumps(shown_entry)}")
        return
    try:
        whole = json.loads(current) if current is not None else {}
    except (OSError, ValueError) as unread:
        print(f'not registered: {setting} could not be read as JSON ({unread}); left as it is')
        return
    place = whole
    for key in keys:
        place = place.setdefault(key, {}) if isinstance(place, dict) else None
    if not isinstance(place, dict):
        print(f"not registered: {setting} holds no object at {'.'.join(keys)}; left as it is")
        return
    if place.get(SERVER_NAME) == entry:
        print(f'already current: {setting}')
        return
    shown = json.dumps({key: {SERVER_NAME: entry} for key in keys[-1:]}, indent=2)
    if not dry_run:
        place[SERVER_NAME] = entry
        _replace_setting(setting, json.dumps(whole, indent=2, ensure_ascii=False) + '\n')
    _show(dry_run, setting, shown)

def into_toml(setting: Host_Path, command: dict, *, dry_run: bool) -> None:
    """Append or replace the server's table in the TOML file SETTING; leave a file that cannot be read."""
    import tomllib
    try:
        text = _read_setting(setting) or ''
        whole = tomllib.loads(text)
    except (OSError, ValueError) as unread:
        print(f'not registered: {setting} could not be read as TOML ({unread}); left as it is')
        return
    found = whole.get('mcp_servers', {}).get(SERVER_NAME)
    wanted = {'url': command['url'], 'http_headers': command.get('headers', {})}
    table = _toml_table(command)
    if found == wanted:
        print(f'already current: {setting}')
        return
    if found is not None:
        replaced = _replace_toml_table(text, table)
        if replaced == text:
            print(f'not registered: {setting} has a [{CODEX_TABLE}] that differs and could not be rewritten; change it to')
            for line in table.splitlines():
                print(f'    {line}')
            return
        try:
            tomllib.loads(replaced)
        except ValueError as invalid:
            print(f'not registered: the updated TOML would be invalid ({invalid}); {setting} was left as it is')
            return
        if not dry_run:
            _replace_setting(setting, replaced)
        _show(dry_run, setting, table)
        return
    if not dry_run:
        separator = '' if not text or text.endswith('\n\n') else '\n' if text.endswith('\n') else '\n\n'
        try:
            tomllib.loads(text + separator + table)
        except ValueError as invalid:
            print(f'not registered: the updated TOML would be invalid ({invalid}); {setting} was left as it is')
            return
        _append_setting(setting, separator + table)
    _show(dry_run, setting, table)

def _json_entry(setting: Host_Path, keys: tuple[str, ...]) -> dict | None:
    """Memar's entry in SETTING, or None when the file has none or cannot be read for a compare."""
    try:
        text = _read_setting(setting)
        if text is None:
            return None
        whole = json.loads(text)
    except (OSError, ValueError):
        return None
    place = whole
    for key in keys:
        if not isinstance(place, dict):
            return None
        place = place.get(key)
    if not isinstance(place, dict):
        return None
    found = place.get(SERVER_NAME)
    return found if isinstance(found, dict) else None

def _toml_entry(setting: Host_Path) -> dict | None:
    """Memar's table in SETTING, or None when the file has none or cannot be read for a compare."""
    import tomllib
    try:
        text = _read_setting(setting)
        if text is None:
            return None
        whole = tomllib.loads(text)
    except (OSError, ValueError):
        return None
    found = whole.get('mcp_servers', {}).get(SERVER_NAME)
    return found if isinstance(found, dict) else None

def stale_settings() -> list[Host_Path]:
    """Each user-level setting that holds Memar's MCP entry with a command that is not current."""
    command = server_command()
    stale: list[Host_Path] = []
    for folder, place in JSON_APPS.values():
        if not Storage_Directory(folder()).exists():
            continue
        setting, keys, entry = place(command)
        found = _json_entry(setting, keys)
        if found is not None and found != entry:
            stale.append(setting)
    if Storage_Directory(codex_dir()).exists():
        setting = host_path_at(codex_dir(), CODEX_SETTING)
        found = _toml_entry(setting)
        wanted = {'url': command['url'], 'http_headers': command.get('headers', {})}
        if found is not None and found != wanted:
            stale.append(setting)
    return stale

def warn_stale() -> None:
    """One line per stale MCP registration, naming the command that refreshes them."""
    for line in stale_lines():
        print(line)

def stale_lines() -> list[str]:
    """One request-owned line per stale MCP registration."""
    return [f'stale: the MCP server in {setting} is not the command the checkout would register; refresh with: {REFRESH}'
            for setting in stale_settings()]

def into_apps(*, dry_run: bool=False) -> None:
    """Register the server in every agent app found that has a user-level MCP setting."""
    root = application_location(URI_Path(''))
    resident = import_module('bundles.memar.services.machine.resident')
    if not dry_run and not resident.await_gateway(root):
        print('not registered: the Memar resident gateway did not start; agent-app MCP settings were left as they are')
        return
    command = server_command()
    found = False
    for folder, place in JSON_APPS.values():
        if Storage_Directory(folder()).exists():
            found = True
            setting, keys, entry = place(command)
            into_json(setting, keys, entry, dry_run=dry_run)
    if Storage_Directory(codex_dir()).exists():
        found = True
        into_toml(host_path_at(codex_dir(), CODEX_SETTING), command, dry_run=dry_run)
    if not dry_run:
        # The resident owns the capability; remove only the obsolete token
        # after a current gateway answered and its MCP registration was refreshed.
        location = import_module('machine.env_location')
        location.remove_user_variable('MEMAR_MCP_TOKEN')
    if not found:
        print('no agent app with an MCP setting is on this machine; nothing registered')
