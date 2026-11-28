"""The Khayyam frontend's verdict on URI-addressed source units.

Source text is supplied by the caller's source catalog; `overrides` provide
proposed content for URIs that are not written yet. Every Go-target tool that
uses the frontend goes through this bridge."""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Sequence

from failures import BridgeFailure


FRONTEND_CHECK = Path(__file__).with_name("frontend_check.ts")


class KhayyamFrontend:
    def __init__(self, sources: dict[str, str]):
        """Analyze URI-addressed source text supplied by the caller's adapter."""
        self.sources = dict(sources)

    def outcomes(self, uris: Sequence[str], overrides: dict[str, str]) -> dict[str, dict]:
        if not uris:
            return {}
        node = shutil.which("node")
        if node is None:
            raise BridgeFailure(["node is not on PATH; run with --no-frontend to skip the Khayyam frontend"])
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / "request.json"
            request.write_text(
                json.dumps({"sources": self.sources, "uris": list(uris), "overrides": overrides}),
                encoding="utf-8",
            )
            completed = subprocess.run(
                [node, str(FRONTEND_CHECK), str(request)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
        if completed.returncode != 0:
            raise BridgeFailure([f"frontend check failed: {completed.stderr.strip()[:400]}"])
        return json.loads(completed.stdout)
