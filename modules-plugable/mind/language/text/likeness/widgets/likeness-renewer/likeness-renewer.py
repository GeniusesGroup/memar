#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class Likeness_Renewer:

    def __init__(self, keeper, source, store) -> None:
        self._keeper = keeper
        self._source = source
        self._store = store
        self._running = False

    def event_handler(self, event) -> None:
        if self._running:
            return
        if event.get('face') == 'response' and event.get('service') == 'likeness-keep':
            if not event.get('renewal_due'):
                return
            scope = event['scope']
        elif event.get('kind') == 'renewal-due':
            raise ValueError('parallel Likeness_RenewalDue types are refused; listen to likeness-keep response')
        else:
            return
        self._running = True
        try:
            self._store.begin_renewal(scope)
            for text_id, text in self._source.texts(scope):
                self._keeper.event_handler({
                    'face': 'response',
                    'service': 'text-place',
                    'verb': 'write',
                    'scope': scope,
                    'name': text_id,
                    'text': text,
                    'created': False,
                })
            self._store.mark_renewed(scope)
        finally:
            self._running = False
