#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class StubLightModel:

    def complete(self, prefix: bytes, suffix: bytes) -> tuple[bytes, str | None]:
        return (b'', None)
