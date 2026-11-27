#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from pathlib import Path
from bundles.memar.services.location.repository import enclosing_repository, is_memar_repository
from bundles.memar.services.location.errors.errors import NoMemarRepository


def resolve_memar_repo(has_configured_repo: bool, configured_repo: Path | None, working_directory: Path) -> Path:
    """Resolve the Memar source repository from its explicit setting or a repository containing the working directory."""
    working = Path(working_directory).resolve()
    if has_configured_repo:
        if configured_repo is None or not Path(configured_repo).is_absolute() or not is_memar_repository(Path(configured_repo)):
            value = '<empty>' if configured_repo is None else str(configured_repo)
            raise NoMemarRepository(f'{value!r} is configured as MEMAR_REPO but is not an absolute Memar repository path; refusing to fall back to the working directory.')
        return Path(configured_repo).resolve()
    found = enclosing_repository(working)
    if found is not None:
        return found
    raise NoMemarRepository(f'no Memar repository is found from {working}: MEMAR_REPO is unset and the folder is inside none. Record one (memar memar_install) or run from inside a Memar repository; nothing was guessed.')
