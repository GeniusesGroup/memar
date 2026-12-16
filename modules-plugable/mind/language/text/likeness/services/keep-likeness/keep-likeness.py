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

class Likeness_Keep:

    def __init__(self) -> None:
        self._request_events = _Face()
        self._response_events = _Face()

    def get_request_events(self):
        return self._request_events

    def get_response_events(self):
        return self._response_events

    def keep(self, scope, holder, id, signature, entries) -> None:
        req = {'face': 'request', 'service': 'likeness-keep', 'verb': 'keep', 'scope': scope, 'holder': holder, 'id': id}
        self._request_events.dispatch_event(req)
        entries.put(scope, holder, id, signature)
        self._response_events.dispatch_event(self._response(scope, 'keep', entries))

    def forget(self, scope, holder, id, entries) -> None:
        req = {'face': 'request', 'service': 'likeness-keep', 'verb': 'forget', 'scope': scope, 'holder': holder, 'id': id}
        self._request_events.dispatch_event(req)
        entries.forget(scope, holder, id)
        self._response_events.dispatch_event(self._response(scope, 'forget', entries))

    def forget_text(self, scope, id, entries) -> None:
        req = {'face': 'request', 'service': 'likeness-keep', 'verb': 'forget-text', 'scope': scope, 'id': id}
        self._request_events.dispatch_event(req)
        entries.forget_text(scope, id)
        self._response_events.dispatch_event(self._response(scope, 'forget-text', entries))

    def _response(self, scope, verb, entries) -> dict:
        renewal_due = False
        compaction_due = False
        renewing = getattr(entries, '_renewal_counts', {}).get(scope) is not None
        baseline = getattr(entries, 'renewed_at', {}).get(scope)
        # A renewal pass keeps through this same response face; do not re-fire renewal_due.
        if (not renewing) and baseline is not None and baseline > 0 and entries.text_count(scope) >= baseline * 2:
            renewal_due = True
        if getattr(entries, 'retired_share', None) is not None and entries.retired_share(scope) > 0.5:
            compaction_due = True
        return {
            'face': 'response',
            'service': 'likeness-keep',
            'verb': verb,
            'scope': scope,
            'renewal_due': renewal_due,
            'compaction_due': compaction_due,
        }
