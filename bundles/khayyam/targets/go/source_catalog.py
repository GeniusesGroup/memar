#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Filesystem adapter that supplies repository source text to the Go target."""

import os
from pathlib import Path

from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, host_path_at


class RepositorySourceCatalog:
    """Read Khayyam source units once and expose them by their declared URI."""

    def __init__(self, repository: Path | str | Host_Path) -> None:
        self.repository = Host_Path(Path(repository).resolve())

    def path_for(self, relative: URI_Path | str) -> Host_Path:
        """Resolve one repository URI at the filesystem adapter boundary."""
        return host_path_at(self.repository, URI_Path(str(relative)))

    def paths_under(self, relative: URI_Path | str, pattern: str) -> list[Host_Path]:
        """List host paths under a repository URI without leaking joins to callers."""
        directory = Path(self.path_for(relative))
        return [Host_Path(path) for path in sorted(directory.rglob(pattern))]

    def relative_to_repository(self, path: Path | str | Host_Path) -> URI_Path:
        return URI_Path(Path(path).relative_to(self.repository).as_posix())

    def read_all(self) -> dict[str, str]:
        sources: dict[str, str] = {}
        if not self.repository.is_dir():
            return sources
        for folder, directories, names in os.walk(self.repository):
            directories[:] = sorted(
                name for name in directories if name not in {".git", "node_modules", "temp"}
            )
            for name in sorted(name for name in names if name.endswith(".kh")):
                uri = Path(folder, name).relative_to(self.repository).as_posix()
                path = self.path_for(uri)
                try:
                    sources[uri] = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
        return sources
