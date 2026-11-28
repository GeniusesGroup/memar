#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""bundles/memar/services/update/services/check.py — `memar memar_update` as a person runs it: what is stale, and with --apply, refreshed.

The question is asked in one place, as one command, rather than as a warning
scattered into whichever verbs happen to run often: each scattered check is
another place to maintain and another verb slowed by a question that is not its
own. The copies are asked through `update_copies`; whether the checkout is
behind the branch it tracks is answered by `update_checkout`, and a run a
person asked for only reports it, printing the command they would run, because
the checkout may hold work nobody committed.

What a project holds — its AGENTS.md section and the file it points at — is not
checked: the project layer has no comparison of its own, and this command
writes into no project, named or not.

It is built to be run unattended as well as by hand: quiet, it prints nothing
when everything is current, and it fails only when the check itself could not
run, or a refresh it was asked for failed — a stale copy is an answer, and so
is a fetch that found no network.

Every `memar` invocation imports this file with the rest of the shelf, so what
only the check needs is imported inside it.
"""
from __future__ import annotations
import sys
from importlib import import_module
from bundles.memar_adaptor.fs.services.storage import Host_Path

def checkout_line(checkout: Host_Path, *, fetch: bool) -> tuple[str | None, str]:
    """A stale line when CHECKOUT is behind its upstream, and what to say when it is not."""
    from bundles.memar.services.update.services.checkout import upstream_of
    standing = upstream_of(checkout, fetch=fetch)
    if standing.branch is None:
        return (None, f'the checkout at {checkout} tracks no upstream, so it was not compared')
    ahead = f', and {standing.ahead} ahead' if standing.ahead else ''
    as_of = f' ({standing.unfetched}; counted against the last fetch)' if standing.unfetched else ''
    if standing.behind:
        if standing.ahead:
            command = f'git -C "{checkout}" status, then reconcile the two by hand'
        else:
            command = f'git -C "{checkout}" pull --ff-only'
        return (f'behind: the Memar checkout at {checkout} is {standing.behind} commit(s) behind {standing.branch}{ahead}{as_of}; to bring it up to date, run: {command}', '')
    return (None, f'the checkout at {checkout} is not behind {standing.branch}{ahead}{as_of}')

def release_line() -> tuple[str | None, str]:
    from machine.env_location import URI_Path, application_location, source_location
    assessment = import_module('bundles.memar.services.update.services.release_why').why(
        source_location(URI_Path('')), application_location(URI_Path(''))
    )
    if not assessment.has_installed_release:
        return ('release: none installed', '')
    if assessment.newer_source_file_uri is not None:
        return (f'release: stale ({assessment.newer_source_file_uri})', '')
    current = import_module('bundles.memar.services.update.services.release_current').current(
        application_location(URI_Path(''))
    )
    return (None, f'release: current {current}')

def install_release() -> bool:
    """Build the next release while the resident answering this request keeps running."""
    from machine.env_location import URI_Path, application_location, source_location
    install = import_module('bundles.memar.services.update.services.release_install').install
    refused = import_module('bundles.memar.services.update.errors.errors').ReleaseRefused
    try:
        name = install(source_location(URI_Path('')), application_location(URI_Path('')))
    except refused as error:
        print(f'error: the release could not be installed: {error}', file=sys.stderr)
        return False
    print(f'release: installed {name}')
    from bundles.memar.services.install.services.machine import ensure_command_on_path
    for line in ensure_command_on_path(application_location(URI_Path('')), source_location(URI_Path(''))):
        print(f'path: {line}')
    return True

def check(checkout: Host_Path, *, apply: bool, quiet: bool, fetch: bool) -> int:
    """Name each stale thing, and with APPLY refresh the copies; the exit status."""
    import subprocess
    from machine.editor_extension import stale_extensions
    from bundles.memar.services.update.services.copies import extension_lines, refresh_extensions, refresh_mcp, refresh_skills, stale_mcp_lines, stale_skill_lines
    try:
        skills = stale_skill_lines()
    except (OSError, subprocess.SubprocessError, RuntimeError) as error:
        print(f'error: the skill copies could not be checked: {error}', file=sys.stderr)
        return 1
    try:
        mcp = stale_mcp_lines()
    except (OSError, subprocess.SubprocessError, RuntimeError) as error:
        print(f'error: the MCP registrations could not be checked: {error}', file=sys.stderr)
        return 1
    extensions = stale_extensions(checkout)
    behind, standing = checkout_line(checkout, fetch=fetch)
    release_stale, release_standing = release_line()
    stale = [*skills, *mcp, *extension_lines(extensions), *([release_stale] if release_stale else []), *([behind] if behind else [])]
    for line in stale:
        print(line)
    if not stale and (not quiet):
        print(f'Memar is current: the skill copies, MCP registrations and editor extensions match {checkout}, {release_standing}, and {standing}.')
    if not apply:
        return 0
    failed = False
    if skills:
        try:
            failed |= not refresh_skills()
        except (OSError, subprocess.SubprocessError) as error:
            print(f'error: the skill copies could not be refreshed: {error}', file=sys.stderr)
            failed = True
    if mcp:
        try:
            failed |= not refresh_mcp()
        except (OSError, subprocess.SubprocessError) as error:
            print(f'error: the MCP registrations could not be refreshed: {error}', file=sys.stderr)
            failed = True
    if extensions:
        trouble = refresh_extensions(checkout, extensions)
        if trouble:
            print(f'error: {trouble}', file=sys.stderr)
            failed = True
    if release_stale and not install_release():
        failed = True
    if behind:
        print('the checkout is left as it is; run the command above to bring it up to date')
    return 1 if failed else 0
