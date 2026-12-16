#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class Likeness_Keeper:

    def __init__(self, holders, terms_from_text, sign, keep, entries, counts=None, scope=None) -> None:
        self._holders = holders
        self._terms_from_text = terms_from_text
        self._sign = sign
        self._keep = keep
        self._entries = entries
        self._counts = counts
        self._scope = scope

    def event_handler(self, event) -> None:
        if event.get('face') != 'response':
            return
        if event.get('service') == 'text-place' and event.get('verb') == 'write':
            scope = event.get('scope', self._scope)
            text_id = event['name']
            text = event['text']
            for holder in self._holders.holders(scope, text_id):
                terms = self._terms_from_text.from_text(text)
                signature = self._sign(terms, self._counts, scope)
                self._keep.keep(scope, holder, text_id, signature, self._entries)
            return
        if event.get('service') == 'text-place' and event.get('verb') == 'remove':
            scope = event.get('scope', self._scope)
            self._keep.forget_text(scope, event['name'], self._entries)
            return
        kind = event.get('kind')
        if kind in ('made', 'changed', 'removed'):
            raise ValueError('parallel Text_Made event types are refused; listen to text-place response')
