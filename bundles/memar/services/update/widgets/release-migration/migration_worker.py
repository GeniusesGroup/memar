#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Callable
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, host_path_at


DEFAULT_BATCH = 100


def _active_release(root: Host_Path) -> str:
    current = __import__(
        "bundles.memar.services.update.services.release_current",
        fromlist=["current"],
    ).current
    return str(current(root))


def worker_command(root: Host_Path, release: str, project: Host_Path, batch: int) -> tuple[str, ...]:
    """Start the migration role in the already verified active single-artifact release."""
    name = "Memar"
    executable = host_path_at(root, URI_Path(f'{release}/{name}'))
    if not executable.is_file():
        raise FileNotFoundError(f"active Memar release executable is missing: {executable}")
    return (str(executable), "--migration-worker", str(project.resolve()), str(batch))


def launch_worker(*, root: Host_Path, release: str, project: Host_Path, batch: int, isolated: bool = True):
    if not isolated:
        raise ValueError("release migration workers must run in an isolated process")
    command = worker_command(root, release, project, batch)
    options = {"creationflags": 0x08000000} if os.name == "nt" else {}
    return subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, close_fds=True, env=dict(os.environ), **options)


def schedule_workers(
    *,
    root: Host_Path,
    release: str,
    batch: int,
    project_folders: Callable[[], tuple[Host_Path, ...]],
    launch: Callable[..., object],
) -> int:
    """Launch one resumable isolated worker per registered project and return immediately."""
    if batch < 1:
        raise ValueError("a migration page must contain at least one item")
    started = 0
    for project in project_folders():
        launch(root=root, release=release, project=project, batch=batch, isolated=True)
        started += 1
    return started


def schedule(root: Host_Path | None = None, *, release: str | None = None, batch: int = DEFAULT_BATCH,
             project_folders: Callable[[], tuple[Host_Path, ...]] | None = None,
             launch: Callable[..., object] | None = None) -> int:
    if root is None:
        locations = __import__("machine.env_location", fromlist=["application_location"])
        root = locations.application_location(locations.URI_Path(''))
    root = Host_Path(Path(root).resolve()) if root is not None else None
    if release is None:
        release = _active_release(root)
    if project_folders is None:
        project_folders = __import__("modules.computer.software.services.project_list",
                                     fromlist=["project_folders"]).project_folders
    return schedule_workers(root=root, release=release, batch=batch,
                            project_folders=project_folders, launch=launch or launch_worker)


def run_worker(project: Host_Path, batch: int) -> None:
    """Resume one project's persisted Task migration until it reaches acceptance."""
    if batch < 1:
        raise ValueError("migration page size must be at least one")
    task = __import__("modules-plugable.management.task.widgets.migrate-content-labels.migrate_content_labels",
                      fromlist=["advance", "verify", "accept"])
    while task.advance(project, batch).more:
        pass
    while task.verify(project, batch).more:
        pass
    result = task.accept(project)
    if result.differences:
        raise RuntimeError("migration acceptance failed: " + result.differences)
