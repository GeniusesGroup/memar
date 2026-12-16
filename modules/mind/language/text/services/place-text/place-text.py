#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class _Face:

    def __init__(self) -> None:
        self._listeners = []

    def add_event_listener(self, callback) -> None:
        if callback not in self._listeners:
            self._listeners.append(callback)

    def remove_event_listener(self, callback) -> None:
        if callback in self._listeners:
            self._listeners.remove(callback)

    def dispatch_event(self, event) -> None:
        for listener in list(self._listeners):
            listener.event_handler(event)

class Text_Place:

    def __init__(self) -> None:
        self._texts: dict[str, tuple[str, int]] = {}
        self._request_events = _Face()
        self._response_events = _Face()

    def get_request_events(self):
        return self._request_events

    def get_response_events(self):
        return self._response_events

    def find_text(self, name: str):
        row = self._texts.get(name)
        if row is None:
            return ('', 0, False)
        text, version = row
        return (text, version, True)

    def write_text(self, name: str, text: str, expected: int=0, expect_absent: bool=False) -> int:
        req = {'face': 'request', 'service': 'text-place', 'verb': 'write', 'name': name, 'text': text, 'expected': expected, 'expect_absent': expect_absent}
        self._request_events.dispatch_event(req)
        present = name in self._texts
        if expect_absent and present:
            raise ValueError('place-changed')
        if present and not expect_absent and self._texts[name][1] != expected:
            raise ValueError('place-changed')
        created = not present
        version = 1 if created else expected + 1
        self._texts[name] = (text, version)
        res = {'face': 'response', 'service': 'text-place', 'verb': 'write', 'name': name, 'text': text, 'version': version, 'created': created}
        self._response_events.dispatch_event(res)
        return version

    def remove_text(self, name: str) -> None:
        req = {'face': 'request', 'service': 'text-place', 'verb': 'remove', 'name': name}
        self._request_events.dispatch_event(req)
        self._texts.pop(name, None)
        res = {'face': 'response', 'service': 'text-place', 'verb': 'remove', 'name': name}
        self._response_events.dispatch_event(res)

    def list_text_names(self, prefix: str='') -> list[str]:
        return sorted(name for name in self._texts if name.startswith(prefix))
