#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""bundles/memar/services/install/services/machine.py — the machine layer of `memar memar_install`: where Memar lives, recorded, and the machine settled around it.

Two environment variables name distinct locations: MEMAR_REPO is the source checkout,
and MEMAR_APP is the installed executable root. This layer writes the canonical values for the current
user and reads them back for everything that needs either location. Nothing else decides them. What the variables say is what
the platform's record of it says, not merely what this process was started with:
a task that opened before the value was written still finds it.

Obtaining the repository is not here, and the reason is where it belongs: the
bootstrap is what puts a checkout on a machine, and this layer is only ever run
from one. So what is left is the recording, the three questions asked on their
own — would a folder be refused, where is Memar, is this checkout one somebody
develops — and the machine around a recorded checkout:

  - writes MEMAR_REPO and MEMAR_APP for the current user, into that user's shell profile on
    POSIX and into the registry-backed user environment on Windows, so it
    survives the task;
  - puts the stable application launcher directly in MEMAR_APP on the user's PATH;
  - installs the editor extensions that checkout ships, under the names their
    own manifests give, writing the checkout's copy over any it installed before;
  - prints the value it wrote and where it wrote it.

What each of those is is asked rather than repeated here:
`bundles/memar/services/location/repository.py` what a Memar repository is,
`bundles/memar/services/update/services/checkout.py` what marks a checkout as a developer's,
`machine/env_location.py` what the location variable
says and where that variable lives, `machine/env_path.py` the user's PATH,
`bundles/memar/services/install/services/target.py` the folder a run would use, `bundles/memar/services/install/services/lock.py` two
tasks at once, `bundles/memar/services/location/memar_location.py` where the checkout and its scratch live,
`machine/editor_extension.py` the editor extensions, and `machine/console.py`
how a step is printed.

A folder that is not a Memar repository is refused, so the variable is never
pointed at an arbitrary directory. A destination under a temporary directory is
refused for the same reason: a copy there is machine-local and does not survive,
which is the failure this layer exists to prevent. `check` prints the folder,
the temporary directory the refusal is decided against, and the refusal a
record would print — or that there would be none. It writes nothing, clones
nothing, and touches neither the variable nor the editor, so the refusal can be
proved on a machine that is already installed.

Two tasks arriving at once never record one folder at once: the recording is
taken under a lock file, and it is idempotent, so the second waits and then
finds the work already done.

MEMAR_REPO and MEMAR_APP take effect for programs started *after* they are written. Other
programs — your editor, your shell, this task's parent — must be restarted
before they see it: a running program does not read a new value. This process
sets it for itself, so the layers `bundles/memar/services/install/install.py` asks after this one, in
this same process, see it. When this process's own copy disagrees with the
record, the record is used and the disagreement is printed.
"""
from __future__ import annotations
from importlib import import_module
_m_lock = import_module('bundles.memar.services.install.services.lock')
lock_path = _m_lock.lock_path
take_lock = _m_lock.take_lock
_m_fs_lock = import_module('bundles.memar_adaptor.fs.services.fs_lock')
release_lock = _m_fs_lock.release_lock
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
_m_repository = import_module('bundles.memar.services.location.repository')
is_memar_repository = _m_repository.is_memar_repository
not_a_repository = _m_repository.not_a_repository
_m_target = import_module('bundles.memar.services.install.services.target')
default_target = _m_target.default_target
full_path = _m_target.full_path
refuse_temporary = _m_target.refuse_temporary
temporary_directory = _m_target.temporary_directory
import os
from pathlib import Path
from machine.console import fail, note, step
from machine.editor_extension import install_extensions
from machine.file_icon import install_khayyam_file_icon
from machine.env_location import APP_VARIABLE, REPO_VARIABLE, memar_app_value, recorded_repo, remove_user_variable, write_user_variable
from machine.env_path import ensure_on_path, remove_from_path
from bundles.memar.services.install.services.development import DEVELOPMENT_KEY, mark_development
is_memar_repository = _m_memar_location.is_memar_repository
not_a_repository = import_module('bundles.memar.services.location.repository').not_a_repository
def _command_shim_name() -> str:
    return 'memar.cmd' if os.name == 'nt' else 'memar'

def _application_target() -> Path:
    value = memar_app_value()
    target = Path(value).expanduser() if value and not is_memar_repository(Path(value).expanduser()) else default_target()
    if not target.is_absolute():
        fail(f'{APP_VARIABLE} must be an absolute path; got {str(target)!r}. Nothing was changed.')
    return target.resolve()

def ensure_resident_startup(root: Path) -> None:
    startup = import_module('bundles.memar.services.machine.resident_startup')
    note(startup.ensure(Path(root)))

def ensure_command_on_path(root: Path, repository: Path | None=None) -> list[str]:
    """Prepend the application root when its stable launcher is present."""
    folder = Path(root)
    shim = _command_shim_name()
    lines = ensure_on_path(folder, lambda d: (d / shim).is_file())
    lines.extend(remove_from_path(Path(root) / 'bin'))
    if repository is not None:
        lines.extend(remove_from_path(Path(repository) / 'bin'))
        lines.extend(remove_from_path(Path(repository) / 'bundles' / 'memar'))
    return lines

def temporary_consequence() -> str:
    """What refusing an install's target under the temporary directory says."""
    return f'Memar installed there would be machine-local and would not survive. Name a folder that persists, such as {default_target()}.'

def report_installed(path: Path, *, dry_run: bool=False) -> None:
    """Say where Memar is already, and bring the machine up to that checkout.

    The bootstrap scripts used to make this decision in their own dialect, before
    the installer existed as the one that answers for every entry point alike.
    They do not decide anything now: they make sure git and Python are here,
    obtain the checkout, and then hand the run to `memar memar_install`. So the
    question whether Memar is already on this machine is asked here, against the
    record, and not by a shell reading a copy of the variable that a task
    opened earlier may not hold.

    A re-run keeps the verified application release current and puts its launcher on PATH when the
    shim is there (older PATH entries are left in place), and writes this
    checkout's editor extension over the installed one: re-running is how an
    agent updates the editor after a change, and a run that only reported would
    leave the editor on the code it was first given. A dry run only says what it
    would do to the editor; PATH is never dry, for the same reason a record is not.
    """
    step(f'Memar is already installed at {path}')
    note(f'{REPO_VARIABLE} = {path}')
    app = _application_target()
    app.mkdir(parents=True, exist_ok=True)
    where = write_user_variable(str(app), APP_VARIABLE)
    os.environ[APP_VARIABLE] = str(app)
    note(f'{APP_VARIABLE} = {app}; written to {where}')
    assessment = import_module('bundles.memar.services.update.services.release_why').why(path, app)
    if not assessment.has_installed_release or not assessment.installed_release_is_current:
        installer = import_module('bundles.memar.services.update.services.release_install').install
        identifier = installer(path, app)
        note(f'active release: {identifier}')
    ensure_resident_startup(app)
    for line in ensure_command_on_path(app, path):
        note(line)
    install_extensions(path, dry_run=dry_run)
    install_khayyam_file_icon(path)

def record(target: Path) -> None:
    if not is_memar_repository(target):
        fail(f'{not_a_repository(target)}, so {REPO_VARIABLE} was not written. Nothing was deleted.')
    step('Recorded the location')
    app = _application_target()
    app.mkdir(parents=True, exist_ok=True)
    where = write_user_variable(str(target), REPO_VARIABLE)
    app_where = write_user_variable(str(app), APP_VARIABLE)
    os.environ[REPO_VARIABLE] = str(target)
    os.environ[APP_VARIABLE] = str(app)
    note(f'{REPO_VARIABLE} = {target}')
    note(f'written to {where}')
    note(f'{APP_VARIABLE} = {app}')
    note(f'written to {app_where}')
    note('other programs must be restarted before they see it')
    step('Verified executable release')
    installer = import_module('bundles.memar.services.update.services.release_install').install
    try:
        identifier = installer(target, app)
    except Exception as error:
        fail(f'the source checkout was recorded, but its executable release could not be installed under {app}: {error}')
    note(f'active release: {identifier}')
    ensure_resident_startup(app)
    step('The memar command')
    for line in ensure_command_on_path(app, target):
        note(line)
    step('Editor extensions')
    install_extensions(target)
    install_khayyam_file_icon(target)
    step(f'Memar source is {target}; application is {app}')

def register(path: str) -> None:
    """Record PATH as where Memar lives, and settle the machine around it.

    Nothing is moved, copied, cloned, or deleted here: the bootstrap has already
    obtained the checkout — a clone, a pull, or the one the user pointed at — so
    what is left is to write down where it is, and everything the machine needs
    beside it. Whether PATH is a Memar repository is asked here, through the
    module that holds the test, and a folder that is not one is refused.
    """
    target = full_path(path)
    refuse_temporary(target, "Memar registered from there would not survive the machine's housekeeping.")
    refuse_bogus_value()
    step('Memar location')
    note(f'target: {target}')
    note('mode: register (the bootstrap obtained this checkout)')
    lock = lock_path(target)
    take_lock(lock)
    try:
        record(target)
    finally:
        release_lock(lock)

def check(path: str) -> None:
    """Ask the temporary-directory check a question, and stop.

    The refusal printed here is the refusal a record would print, because it is
    the refusal, and nothing after it runs: no clone, no write to the variable,
    nothing written to the editor. That is what makes the refusal provable on a
    machine that already has Memar on it.
    """
    target = full_path(path)
    step('Checking a target')
    note(f'target: {target}')
    note(f'temporary directory: {temporary_directory()}')
    refuse_temporary(target, temporary_consequence())
    note('not refused: that folder is not under the temporary directory')

def print_root() -> None:
    """Print where Memar is, and nothing else.

    A program that needs to find Memar has three ways to learn where it is, and
    this is the one that survives all of them. A recorded environment variable
    answers only when the program was started after the install and after the
    shell read it; a path typed into a configuration answers only while that
    configuration is intact. Asking the installed command answers by definition,
    because the command is the thing installed — the same reason `go env GOROOT`
    is how a program asks a Go toolchain where it lives rather than reading a
    variable the toolchain also writes.

    It lives here rather than among the content verbs because it is not about
    content: where Memar lives is what the installer decides, so this is the
    installer's own question. One line on stdout and nothing else, so it can be
    captured by substitution without parsing.
    """
    print(_application_target())

def mark_developer() -> None:
    """Mark the recorded checkout, else this one, as where Memar is developed, and stop.

    Its own mode rather than a flag on a bare run, because a bare run puts Memar
    into the project it is run from, and a developer runs this from inside the
    checkout, which is not a project to install into. What the mark is, and where
    it is kept, is `bundles/memar/services/install/services/development.py`'s.
    """
    checkout = recorded_repo() or _m_memar_location.memar_repository()
    if not is_memar_repository(checkout):
        fail(f'{not_a_repository(checkout)}, so nothing was marked')
    try:
        mark_development(checkout)
    except (OSError, RuntimeError) as error:
        fail(f'{checkout} could not be marked as a development checkout: {error}')
    step(f'{checkout} is marked as a development checkout')
    note('the daily update checks and reports it, and never moves it')
    note(f'to undo: git -C "{checkout}" config --unset {DEVELOPMENT_KEY}')
