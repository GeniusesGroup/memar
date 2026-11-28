#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""bundles/memar/services/update/services/daily.py — `memar memar_update` once a day in the background, and the one line it leaves.

Most people with Memar never develop it, and nothing reminds them to update it:
`memar memar_update` answers when asked, and nobody asks. So this file asks the
router to run it before every verb — its `describe` registers no verb and
returns `before` — and the first verb of the day schedules `memar memar_update
--background` as scheduled work on the same resident, then goes on with what it was asked
without waiting for it. The foreground command's output and exit status are
what they would have been: nothing here writes to stdout, and nothing here
raises. The background run itself comes through the router too, and is asked
nothing here: it is the day's run, and a notice is for a person.

What the background run found is left as one line, and the next `memar`
command prints it on stderr and removes it, so it is printed once. A line is
left only when something needs a person or changed under them: the checkout
was brought up to date, it is behind and was not, a copy was refreshed, or the
run could not check. A day on which everything was current leaves nothing.

That once-shown line is the one way Memar tells a person of something a
command they did not run did to them, so another service leaves its own here
too, on a subject of its own. Each subject keeps a
notice file of its own, so one never replaces another's; a newer line on the
update replaces one not yet printed, since only the latest state of the
checkout matters, and a service that reports separate events adds its line
after the last instead.

Three things stop the run before it starts, and each is checked first, so a
stopped run costs nothing: `memar memar_update` itself, which is already the
question; a test run, which must never reach the machine it runs on; and
MEMAR_NO_AUTO_UPDATE set to anything but empty or 0. A notice left is still
printed under that opt-out, because the opt-out stops the update and a notice
may be about something else; a test run prints none. The once-a-day guard is
`s_lock.claim_today`, the one the task sweep asks too, and two runs
at once are kept apart by a lock from the same module: a run that finds it held
goes away rather than waiting, because the run holding it is doing the same
work.

The day's marker, the lock, the notices, and the log live in `temp/update/` of
the Memar root, which the checkout's `.gitignore` already covers, so a run
leaves nothing git sees.

Every `memar` invocation imports this file, so what only a run needs — the
lock, the Memar root, the test-run check, a child process — is imported
where it is used.
"""
from __future__ import annotations
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
_m_fs_lock = import_module('bundles.memar_adaptor.fs.services.fs_lock')
claim_today = _m_fs_lock.claim_today
release_lock = _m_fs_lock.release_lock
try_lock = _m_fs_lock.try_lock
_m_test_scratch = import_module('modules.process.test.services.test_scratch')
in_test_run = _m_test_scratch.in_test_run
import contextlib
import os
import sys
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Callable
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, Storage_Directory, Storage_File, host_path_at
OPT_OUT_VARIABLE = 'MEMAR_NO_AUTO_UPDATE'
from modules.process.service.primitive.call_name import call_name
from bundles.memar_adaptor.cli.call_names import LegacyDetails
UPDATE_DETAILS = LegacyDetails('Memar', 'Update')
UPDATE_VERB = call_name(UPDATE_DETAILS)
BACKGROUND_FLAG = '--background'
UPDATE_DIRNAME = 'update'
DAILY_MARKER_NAME = 'update.daily'
LOCK_NAME = 'update.lock'
NOTICE_SUFFIX = '.notice'
UPDATE_SUBJECT = 'update'
NOTICE_NAME = f'{UPDATE_SUBJECT}{NOTICE_SUFFIX}'
LOCK_STALE_SECONDS = 15 * 60

def state_dir(working: str | Path | None=None, *, environ: Mapping[str, str] | None=None) -> Host_Path:
    """Where the day's marker, the lock, the notice, and the log live: temp/update/."""
    directory = _m_memar_location.workspace_location(
        URI_Path(f'{_m_memar_location.TEMP_DIRNAME}/{UPDATE_DIRNAME}'),
        None if working is None else Path(working),
        environ=environ,
    )
    Storage_Directory(directory).ensure()
    return directory

def suppressed(environ: Mapping[str, str], *, testing: bool) -> str | None:
    """Why no daily run may start here, or None."""
    if testing:
        return 'this is a test run'
    if environ.get(OPT_OUT_VARIABLE, '').strip() not in ('', '0'):
        return f'{OPT_OUT_VARIABLE} is set'
    return None

def start_daily(directory: Host_Path, *, working: str | None=None, environ: Mapping[str, str] | None=None) -> bool:
    """Start today's background run if this is the first ask today; whether it was started."""
    marker = host_path_at(directory, URI_Path(DAILY_MARKER_NAME))
    if not claim_today(marker):
        return False
    from bundles.memar.services.machine.resident import ask
    request_env = dict(os.environ if environ is None else environ)
    request_cwd = working or os.getcwd()
    request = {
        'kind': 'words',
        'argv': [UPDATE_VERB, BACKGROUND_FLAG],
        'cwd': request_cwd,
        'env': request_env,
    }
    answer = ask(
        _m_memar_location.workspace_location(URI_Path(''), Path(request_cwd), environ=environ),
        {'schedule': request},
    )
    if answer is None or answer.get('scheduled') is not True:
        Storage_File(marker).delete()
        return False
    return True

def take_notice(directory: Host_Path) -> str | None:
    """The lines left for the next command, each subject's removed as it is read, so each is printed once."""
    said = []
    try:
        notices = sorted(
            (relative, file)
            for relative, file in Storage_Directory(directory).iter_files()
            if '/' not in str(relative) and str(relative).endswith(NOTICE_SUFFIX)
        )
    except OSError:
        return None
    for relative, notice in notices:
        taken = Storage_Directory(directory).get_file_by_path(URI_Path(f'{relative}.{os.getpid()}'))
        try:
            notice.move_to(taken)
        except OSError:
            continue
        try:
            said.append(taken.get_file_data().decode('utf-8').strip())
        except OSError:
            pass
        finally:
            taken.delete()
    return '\n'.join((line for line in said if line)) or None

def leave_notice(directory: Host_Path, line: str) -> None:
    """Leave LINE for the next `memar` command to print, replacing the one not yet printed."""
    store = Storage_Directory(directory)
    notice = store.get_file_by_path(URI_Path(NOTICE_NAME))
    written = store.get_file_by_path(URI_Path(f'{NOTICE_NAME}.new.{os.getpid()}'))
    written.replace_bytes((line.strip() + '\n').encode('utf-8'))
    written.move_to(notice)

@contextlib.contextmanager
def daily_run(directory: Host_Path) -> Iterator[bool]:
    """Hold the run's lock for its length; yields False when another run holds it."""
    lock = host_path_at(directory, URI_Path(LOCK_NAME))
    held = try_lock(lock, LOCK_STALE_SECONDS)
    try:
        yield held
    finally:
        if held:
            release_lock(lock)

def before_verb(verb: str | None, *, environ: Mapping[str, str]=os.environ, testing: bool | None=None,
                working: str | None=None, error=None) -> None:
    """What runs before VERB: print the notices left for it, then start today's run.

    Never raises and never writes to stdout: whatever fails here is the daily
    run's, and the command the person asked for goes on exactly as it would have.
    """
    notice = None
    error = sys.stderr if error is None else error
    try:
        if in_test_run() if testing is None else testing:
            return
        if suppressed(environ, testing=False):
            directory = _m_memar_location.workspace_location(
                URI_Path(f'{_m_memar_location.TEMP_DIRNAME}/{UPDATE_DIRNAME}'),
                None if working is None else Path(working),
                environ=environ,
            )
            notice = take_notice(directory)
        else:
            directory = state_dir(working, environ=environ)
            notice = take_notice(directory)
            if verb != UPDATE_VERB:
                start_daily(directory, working=working, environ=environ)
    except (Exception, SystemExit):
        pass
    if notice:
        error.write(''.join((f'memar: {line}\n' for line in notice.splitlines())))

def before(argv: list[str], *, context=None) -> None:
    """What the router runs before every verb, given ARGV as typed: `before_verb` on its first word.

    The background run is the day's run itself, so it takes no notice meant
    for the next command a person types.
    """
    if argv[:1] == [UPDATE_VERB] and BACKGROUND_FLAG in argv:
        return
    if context is None:
        before_verb(argv[0] if argv else None)
    else:
        before_verb(argv[0] if argv else None, environ=context.env, working=context.cwd, error=context.stderr)

def describe(verbs) -> Callable[[list[str]], None]:
    return before
