#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""Task-owned migration checkpoint edges in the project's already bound Graph_Store."""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from importlib import import_module
from typing import Any

_adopt_name = import_module("modules.identity.identifier.adopt").adopt_name
_text = import_module("modules.identity.identifier.spelling").text
_side = import_module("modules-plugable.math.graph.side_structural")
_graph = import_module("modules-plugable.math.graph.graph")
_store = _graph

_ISSUED = datetime(2026, 11, 27, tzinfo=timezone.utc)
_ROOT = "memar://modules-plugable/management/task/migrate-content-labels/"
STATE_NODE = _adopt_name(_ROOT + "state/v1", _ISSUED)
HAS_STATE = _adopt_name(_ROOT + "relation/has-state", _ISSUED)
STATE_OF = _adopt_name(_ROOT + "relation/state-of", _ISSUED)
MIGRATION_VERSION = _text(_adopt_name(_ROOT + "release-migration/v1", _ISSUED))
_FIELD_NAMES = ("version", "phase", "cursor", "verify_cursor", "graph_state", "visited",
                "converted", "verified", "accepted", "failures")
_FIELDS = {name: _text(_adopt_name(_ROOT + "field/" + name.replace("_", "-"), _ISSUED))
           for name in _FIELD_NAMES}
DEFAULT_STATE = {
    "version": MIGRATION_VERSION,
    "phase": "convert",
    "cursor": "",
    "verify_cursor": "",
    "graph_state": "",
    "visited": 0,
    "converted": 0,
    "verified": False,
    "accepted": False,
    "failures": "",
}
PAGE_KEYS = 1000


class MigrationStateStore:
    """Read and write the one versioned Task migration-state edge in a Graph_Store."""

    def __init__(self, graph: Any) -> None:
        self.graph = graph

    def read(self) -> dict:
        query = _graph.Graph_ListSidesQuery(STATE_NODE, HAS_STATE)
        sides = self.graph.list_sides(query)
        if isinstance(sides, (_store.Refused, _store.Unavailable)):
            raise RuntimeError(f"cannot read Task migration checkpoint: {sides!r}")
        if not sides:
            return dict(DEFAULT_STATE)
        side = sides[0]
        fields = _side.fields_map_or_refuse(side.Fields)
        if fields is None:
            raise RuntimeError("Task migration checkpoint has malformed fields")
        state = dict(DEFAULT_STATE)
        for name, key in _FIELDS.items():
            if key in fields:
                state[name] = fields[key]
        return state

    def write(self, state: dict) -> None:
        values = dict(DEFAULT_STATE)
        values.update({key: state[key] for key in DEFAULT_STATE if key in state})
        fields = _side.encode_fields_map({_FIELDS[key]: values[key] for key in _FIELD_NAMES})
        change = _graph.Graph_EnsureSide(STATE_NODE, HAS_STATE, STATE_OF, STATE_NODE, fields)
        self.graph.ensure_side(change)

    def fingerprint(self) -> str:
        """Hash all current Graph_Store records except this checkpoint's own edge records."""
        ignored = self._checkpoint_prefixes()
        digest = hashlib.sha256()
        after = None
        while True:
            keys = self.graph.list(after=after, limit=PAGE_KEYS)
            if isinstance(keys, (_store.Refused, _store.Unavailable)):
                raise RuntimeError(f"cannot scan the bound Graph_Store: {keys!r}")
            if not keys:
                break
            values = self.graph.get(keys)
            for key, held in zip(keys, values):
                if any(key.startswith(prefix) for prefix in ignored):
                    continue
                digest.update(len(key).to_bytes(4, "big"))
                digest.update(key)
                if isinstance(held, _store.Found):
                    digest.update(len(held.value).to_bytes(8, "big"))
                    digest.update(held.value)
                else:
                    digest.update(b"absent")
            after = keys[-1]
            if len(keys) < PAGE_KEYS:
                break
        return digest.hexdigest()

    def _checkpoint_prefixes(self) -> tuple[bytes, ...]:
        tags = (_graph._TAG_LAYOUT, _graph._TAG_COMPACT, _graph._TAG_IN_COMPACT,
                _graph._TAG_PER_EDGE, _graph._TAG_IN_PER_EDGE)
        prefixes = []
        for relation in (HAS_STATE, STATE_OF):
            for tag in tags:
                if tag == _graph._TAG_LAYOUT:
                    prefixes.append(self.graph._layout_key(STATE_NODE, relation))
                elif tag in (_graph._TAG_COMPACT, _graph._TAG_IN_COMPACT):
                    prefixes.append(self.graph._adj_key(tag, STATE_NODE, relation))
                else:
                    prefixes.append(self.graph._per_edge_prefix(tag, STATE_NODE, relation))
        return tuple(prefixes)
