#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""bundles/memar/services/update/services/background.py — the daily run: the checkout fast-forwarded, the copies refreshed, one line left.

`memar memar_update --background` is the run the launcher starts once a day through
`update_daily`, which owns when it starts, its lock, and the line it leaves
for the next command. It does what `--apply` does, through `update_copies`,
and before that asks `update_checkout.fast_forward` to bring the checkout up
to date — which that module does only for a consumer's checkout, and refuses
for any checkout that is marked, or looks, like someone's work on Memar.

Nobody is watching it, so what it prints goes to its log, and what a person
needs is the one line: the checkout moved, or is behind and why it was not
moved, or which copies were refreshed, or which could not be and what to run.
A failure in one step is said in that line and stops no other step.

Every `memar` invocation imports this file with the rest of the shelf, so what
only the run needs is imported inside it.
"""
from __future__ import annotations
import time
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, Storage_File
RELEASE_LOG = 'memar.log'
WANTED = 'a newer release is wanted'

def background_update(checkout: Host_Path, *, fetch: bool) -> str:
    """Bring a consumer's CHECKOUT up to date, refresh what is stale, and return the line a person needs, or ''."""
    import subprocess
    from machine.editor_extension import stale_extensions
    from bundles.memar.services.update.services.checkout import fast_forward
    from bundles.memar.services.update.services.copies import REFRESH, refresh_extensions, refresh_mcp, refresh_skills, stale_mcp_lines, stale_skill_lines
    said = []
    forwarded = fast_forward(checkout, fetch=fetch)
    standing = forwarded.standing
    if forwarded.moved:
        said.append(f'Memar was updated: {checkout} moved {forwarded.moved} commit(s) forward to {standing.branch}')
    elif standing.behind:
        said.append(f"Memar is {standing.behind} commit(s) behind {standing.branch} and was not updated because {' and '.join(forwarded.refused)}; `memar memar_update` says what to run")
    print(f"checkout: {standing}; moved {forwarded.moved}; refused: {forwarded.refused or 'nothing'}")
    refreshed = []
    try:
        skills = stale_skill_lines()
        if skills and refresh_skills():
            refreshed.append(f'{len(skills)} skill copy(ies)')
        elif skills:
            said.append(f'the stale skill copies could not be refreshed; run `{REFRESH}`')
    except (OSError, subprocess.SubprocessError, RuntimeError) as error:
        print(f'error: the skill copies could not be checked or refreshed: {error}')
        said.append('the daily update could not check the skill copies; run `memar memar_update`')
    try:
        mcp = stale_mcp_lines()
        if mcp and refresh_mcp():
            refreshed.append(f'{len(mcp)} MCP registration(s)')
        elif mcp:
            said.append(f'the stale MCP registrations could not be refreshed; run `{REFRESH}`')
    except (OSError, subprocess.SubprocessError, RuntimeError) as error:
        print(f'error: the MCP registrations could not be checked or refreshed: {error}')
        said.append('the daily update could not check the MCP registrations; run `memar memar_update`')
    extensions = stale_extensions(checkout)
    if extensions:
        trouble = refresh_extensions(checkout, extensions)
        if trouble:
            print(f'error: {trouble}')
            said.append(trouble)
        else:
            refreshed.append(f'{len(extensions)} editor extension(s), so reload the editor window')
    if refreshed:
        said.append('stale copies refreshed: ' + ', '.join(refreshed))
    return '; '.join(said)

def release_wanted() -> None:
    from machine.env_location import URI_Path, application_location, source_location
    assessment = import_module('bundles.memar.services.update.services.release_why').why(
        source_location(URI_Path('')), application_location(URI_Path(''))
    )
    if assessment.has_installed_release and assessment.installed_release_is_current:
        return
    why = 'none installed' if not assessment.has_installed_release else str(assessment.newer_source_file_uri)
    from bundles.memar.services.location.memar_location import workspace_location, TEMP_DIRNAME
    log = workspace_location(URI_Path(f'{TEMP_DIRNAME}/{RELEASE_LOG}'))
    try:
        said = [line for line in Storage_File(log).get_file_data().decode('utf-8').splitlines()
                if f'memar: {WANTED}' in line]
    except OSError:
        said = []
    today = time.strftime('%Y-%m-%d', time.gmtime())
    if said and said[-1].startswith(today):
        return
    stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    Storage_File(log).append_bytes(f'{stamp} memar: {WANTED} ({why}); run memar memar_update --apply\n'.encode('utf-8'))

def run_in_background(checkout: Host_Path, *, fetch: bool) -> int:
    """The daily run on CHECKOUT: one at a time, its line left for the next `memar` command."""
    from bundles.memar.services.update.services.daily import daily_run, leave_notice, state_dir
    directory = state_dir()
    with daily_run(directory) as held:
        if not held:
            print('another update is running, so this one stops')
            return 0
        line = background_update(checkout, fetch=fetch)
        try:
            release_wanted()
        except (OSError, RuntimeError) as error:
            print(f'error: the release could not be checked: {error}')
        print(f"notice: {line or 'none'}")
        if line:
            leave_notice(directory, line)
    return 0
