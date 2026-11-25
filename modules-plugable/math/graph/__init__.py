"""Optional Graph capabilities and a temporary import bridge for the old path.

Canonical modules live directly under modules-plugable.math.graph. The
virtual store package only lets existing callers finish migrating; remove
this bridge after no caller imports modules-plugable.math.graph.store.
"""
from __future__ import annotations

import os
import sys
import types

_legacy_name = f"{__name__}.store"
if _legacy_name not in sys.modules:
    _legacy = types.ModuleType(_legacy_name)
    _legacy.__package__ = _legacy_name
    _legacy.__path__ = [os.path.dirname(__file__)]
    sys.modules[_legacy_name] = _legacy
