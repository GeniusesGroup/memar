#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class Text_Index_Memory_Store:

    def __init__(self) -> None:
        self.entries: dict[tuple, dict[str, str]] = {}
        self.postings: dict[tuple, list[tuple]] = {}
        self.term_entries: dict[tuple, dict[str, str]] = {}
        self.term_postings: dict[tuple, list[tuple]] = {}
        self.fields: dict[tuple, dict[object, set[object]]] = {}

    def replace_terms(self, scope, holder, id, terms) -> None:
        held = {str(term.id): term.surface for term in terms}
        key = (scope, holder, id)
        old = self.term_entries.get(key, {})
        for term_id in old:
            bucket = self.term_postings.get((scope, term_id), [])
            self.term_postings[(scope, term_id)] = [row for row in bucket if row != (id, holder)]
        self.term_entries[key] = held
        for term_id in held:
            bucket = self.term_postings.setdefault((scope, term_id), [])
            if (id, holder) not in bucket:
                bucket.append((id, holder))

    def has_term_entry(self, scope, holder, id) -> bool:
        return (scope, holder, id) in self.term_entries

    def term_surfaces(self, scope, holder, id) -> set[str]:
        return set(self.term_entries.get((scope, holder, id), {}).values())

    def get_term_posting_count(self, scope, term) -> int:
        return len(self.term_postings.get((scope, str(term.id)), ()))

    def get_term_posting_at(self, scope, term, position: int):
        return self.term_postings.get((scope, str(term.id)), ())[position]

    def replace(self, scope, holder, id, labels) -> None:
        key = (scope, holder, id)
        old = self.entries.pop(key, {})
        for label_id in old:
            bucket = self.postings.get((scope, label_id), [])
            self.postings[(scope, label_id)] = [row for row in bucket if row != (id, holder)]
        held = {_label_key(label): label.title for label in labels}
        self.entries[key] = held
        for label_id in held:
            bucket = self.postings.setdefault((scope, label_id), [])
            row = (id, holder)
            if row not in bucket:
                bucket.append(row)

    def retire(self, scope, holder, id) -> None:
        key = (scope, holder, id)
        old = self.entries.pop(key, {})
        for label_id in old:
            bucket = self.postings.get((scope, label_id), [])
            self.postings[(scope, label_id)] = [row for row in bucket if row != (id, holder)]
        self.fields.pop(key, None)

    def retire_text(self, scope, id) -> None:
        for key in [key for key in self.entries if key[0] == scope and key[2] == id]:
            self.retire(key[0], key[1], key[2])
        for key in [key for key in self.term_entries if key[0] == scope and key[2] == id]:
            old = self.term_entries.pop(key)
            for term_id in old:
                bucket = self.term_postings.get((scope, term_id), [])
                self.term_postings[(scope, term_id)] = [row for row in bucket if row != (id, key[1])]
            self.fields.pop(key, None)

    def has_entry(self, scope, holder, id) -> bool:
        return (scope, holder, id) in self.entries

    def label_titles(self, scope, holder, id) -> set[str]:
        return set(self.entries.get((scope, holder, id), {}).values())

    def replace_fields(self, scope, holder, id, fields) -> None:
        """Replace all typed values on one entry.

        Accepts the protocol-shaped Text_Index_Fields value (GetCount/GetAt,
        then field key/value properties), or a mapping/iterable for Python
        compositions and tests.
        """
        values: dict[object, set[object]] = {}
        for key, value in _field_pairs(fields):
            held = value if isinstance(value, (set, frozenset, tuple, list)) else (value,)
            values.setdefault(key, set()).update(held)
        self.fields[(scope, holder, id)] = values

    def get_label_posting_count(self, scope, label) -> int:
        return len(self.postings.get((scope, _label_key(label)), ()))

    def get_label_posting_at(self, scope, label, position: int):
        return self.postings.get((scope, _label_key(label)), ())[position]

    def get_field_value_count(self, scope, holder, id, key) -> int:
        return len(self.fields.get((scope, holder, id), {}).get(key, ()))

    def get_field_value_at(self, scope, holder, id, key, position: int):
        values = sorted(self.fields.get((scope, holder, id), {}).get(key, ()), key=str)
        return values[position]

    def entry_matches_preds(self, scope, holder, id, preds) -> bool:
        entry_fields = self.fields.get((scope, holder, id), {})
        for key, exclude, wanted in _predicates(preds):
            found = entry_fields.get(key, set())
            overlaps = not found.isdisjoint(wanted)
            if overlaps == exclude:
                return False
        return True


def _call_or_attr(value, snake: str, kh: str, attr: str):
    method = getattr(value, snake, None) or getattr(value, kh, None)
    return method() if method is not None else getattr(value, attr)


def _label_key(label) -> str:
    return str(label.get('id', label) if isinstance(label, dict) else getattr(label, 'id', label))


def _field_pairs(fields):
    if fields is None:
        return ()
    if hasattr(fields, 'get_count') or hasattr(fields, 'GetCount'):
        count = _call_or_attr(fields, 'get_count', 'GetCount', 'count')
        get_at = getattr(fields, 'get_at', None) or getattr(fields, 'GetAt', None)
        result = []
        for i in range(int(count)):
            field = get_at(i)
            result.append((_call_or_attr(field, 'get_key', 'GetKey', 'key'), _call_or_attr(field, 'get_value', 'GetValue', 'value')))
        return result
    return fields.items() if hasattr(fields, 'items') else fields


def _predicates(preds):
    if preds is None:
        return ()
    if hasattr(preds, 'get_count') or hasattr(preds, 'GetCount'):
        count = _call_or_attr(preds, 'get_count', 'GetCount', 'count')
        get_at = getattr(preds, 'get_at', None) or getattr(preds, 'GetAt', None)
        preds = [get_at(i) for i in range(int(count))]
    result = []
    for pred in preds:
        if isinstance(pred, dict):
            key = pred['key']
            exclude = bool(pred.get('exclude', False))
            values = pred.get('values', ())
        else:
            key = _call_or_attr(pred, 'get_key', 'GetKey', 'key')
            exclude = bool(_call_or_attr(pred, 'get_exclude', 'GetExclude', 'exclude'))
            count = _call_or_attr(pred, 'get_value_count', 'GetValueCount', 'values')
            get_at = getattr(pred, 'get_value_at', None) or getattr(pred, 'GetValueAt', None)
            values = [get_at(i) for i in range(int(count))] if get_at is not None else count
        result.append((key, exclude, set(values)))
    return result
