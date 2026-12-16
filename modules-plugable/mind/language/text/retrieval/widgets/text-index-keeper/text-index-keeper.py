#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module

NoTerms = import_module(
    'modules-plugable.mind.language.text.likeness.widgets.terms-from-text.terms-from-text'
).NoTerms

class Text_Index_Keeper:

    def __init__(self, holders, terms_from_text, upsert, postings, store, scope=None) -> None:
        self._holders = holders
        self._terms_from_text = terms_from_text
        self._upsert = upsert
        self._postings = postings
        self._store = store
        self._scope = scope

    def event_handler(self, event) -> None:
        if event.get('face') != 'response':
            return
        if event.get('service') == 'text-place' and event.get('verb') == 'write':
            scope = event.get('scope', self._scope)
            text_id = event['name']
            text = event['text']
            holders = list(self._holders.holders(scope, text_id))
            if not holders:
                return
            try:
                terms = self._terms_from_text.from_text(text)
            except NoTerms:
                terms = []
            for holder in holders:
                self._upsert.Invoke(scope, holder, text_id, terms, self._postings)
            return
        if event.get('service') == 'text-place' and event.get('verb') == 'remove':
            scope = event.get('scope', self._scope)
            self._store.retire_text(scope, event['name'])
            return
        if event.get('kind') in ('made', 'changed', 'removed'):
            raise ValueError('parallel Text_Made event types are refused; listen to text-place response')
