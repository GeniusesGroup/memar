# For license and copyright information please see the LEGAL file in the code repository

"""The resident's authenticated loopback MCP HTTP endpoint."""

from __future__ import annotations

DEFAULT_PORT = 49371
PORT_ENV = "MEMAR_MCP_PORT"
PATH = "/mcp"


def port() -> int:
    import os

    raw = os.environ.get(PORT_ENV, str(DEFAULT_PORT)).strip()
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{PORT_ENV} must be an integer TCP port") from None
    if not 0 <= value <= 65535:
        raise ValueError(f"{PORT_ENV} must be from 0 to 65535")
    if value == 0:
        raise ValueError(f"{PORT_ENV} must select a nonzero TCP port")
    return value


def url(value: int | None = None) -> str:
    selected = port() if value is None else value
    if not 1 <= selected <= 65535:
        raise ValueError("the MCP endpoint needs a nonzero TCP port")
    return f"http://127.0.0.1:{selected}{PATH}"


