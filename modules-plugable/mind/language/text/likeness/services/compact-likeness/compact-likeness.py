#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.service.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

class Likeness_Compact:

    def __init__(self, store=None) -> None:
        self._store = store

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, req) -> None:
        store = req['store']
        scope = req['scope']
        store.remove_retired(scope)

    def event_handler(self, event) -> None:
        if event.get('face') == 'response' and event.get('service') == 'likeness-keep':
            if not event.get('compaction_due') or self._store is None:
                return
            self._store.remove_retired(event['scope'])
            return
        if event.get('kind') == 'compaction-due':
            raise ValueError('parallel Likeness_CompactionDue types are refused; listen to likeness-keep response')
