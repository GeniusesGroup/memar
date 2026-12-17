#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

TIER = 'unit'
BUDGET_SECONDS = 60

import ast
import io
import sys
import threading
import tokenize
import unittest
from importlib import import_module
from pathlib import Path

TOP = next(p for p in Path(__file__).resolve().parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
sys.path.insert(0, str(TOP))
sys.dont_write_bytecode = True
record_module = import_module('modules-plugable.computer.memory.record.record')
entries = import_module('modules-plugable.computer.memory.record._entries')
errors = import_module('modules-plugable.computer.memory.record.errors.errors')
volatile = import_module('modules.computer.memory.volatile.volatile')

ABSENT = entries.ABSENT
Found = entries.Found
Committed = entries.Committed
Conflict = entries.Conflict
Refused = entries.Refused
Refusal = entries.Refusal
Unavailable = entries.Unavailable
token = entries.token
key = record_module.key
LABELS = record_module.LABELS
labels_value = record_module.labels_value


def ident(instant: int, n: int) -> bytes:
    return instant.to_bytes(8, 'big') + n.to_bytes(8, 'big')


def page_all(call, limit, descending):
    result, after = [], None
    while True:
        page = call(after=after, limit=limit, descending=descending)
        result.extend(page)
        if len(page) < limit:
            return tuple(result)
        after = page[-1]


class RecordBehavior(unittest.TestCase):
    def setUp(self):
        self.provider = volatile.Volatile()
        self.record = self.provider.open_record(needs=None)

    def write(self, pairs):
        self.assertEqual(self.record.batch([], pairs), Committed())

    def test_parts_are_independent_and_report_tokens(self):
        x, y = ident(1000, 1), ident(1000, 2)
        self.write([(key(x, 'alpha'), b'1'), (key(x, 'beta'), b''), (key(y, 'alpha'), b'3')])
        self.assertEqual(self.record.parts([x, y, ident(1000, 3)]), [
            (('alpha', token(b'1')), ('beta', token(b''))),
            (('alpha', token(b'3')),),
            ABSENT,
        ])
        self.write([(key(x, 'alpha'), b'changed')])
        self.assertEqual(self.record.get([key(x, 'alpha'), key(x, 'beta'), key(y, 'alpha')]), [
            Found(b'changed', token(b'changed')), Found(b'', token(b'')), Found(b'3', token(b'3'))
        ])

    def test_conflict_leaves_all_parts_and_labels_unchanged(self):
        at, one, two = ident(3000, 1), ident(1, 1), ident(2, 2)
        content, labels = key(at, 'content'), key(at, LABELS)
        self.write([(content, b'a'), (labels, labels_value([one]))])
        state = self.record.state()
        self.assertEqual(self.record.batch([(content, token(b'stale'))], [
            (content, b'b'), (labels, labels_value([two]))
        ]), Conflict(0))
        self.assertEqual(self.record.state(), state)
        self.assertEqual(self.record.get([content, labels]), [
            Found(b'a', token(b'a')), Found(labels_value([one]), token(labels_value([one])))
        ])
        self.assertEqual(self.record.scan([one]), (at,))
        self.assertEqual(self.record.scan([two]), ())

    def test_malformed_writes_leave_state_unchanged(self):
        at, one, two = ident(3000, 1), ident(1, 1), ident(2, 2)
        self.write([(key(at, 'alpha'), b'a'), (key(at, LABELS), labels_value([one]))])
        state = self.record.state()
        for bad in ([(at + b'Bad', b'v')], [(key(at, LABELS), two + one)],
                    [(key(at, LABELS), one + one)], [(key(at, LABELS), one + bytes(1))]):
            with self.subTest(bad=bad):
                result = self.record.batch([], bad)
                self.assertIsInstance(result, Refused)
                self.assertEqual(result.reason, Refusal.MALFORMED)
                self.assertEqual(self.record.state(), state)
                self.assertEqual(self.record.scan([one]), (at,))

    def test_labels_require_non_label_content(self):
        at, label = ident(4500, 1), ident(45, 1)
        state = self.record.state()
        answer = self.record.batch([], [(key(at, LABELS), labels_value([label]))])
        self.assertIsInstance(answer, Refused)
        self.assertEqual(answer.reason, Refusal.MALFORMED)
        self.assertEqual(self.record.state(), state)
        self.assertEqual(self.record.parts([at]), [ABSENT])
        self.assertEqual(self.record.nodes(), ())
        self.assertEqual(self.record.scan([label]), ())
        self.write([(key(at, 'content'), b''), (key(at, LABELS), labels_value([label]))])
        self.assertEqual(self.record.parts([at]), [
            (('content', token(b'')), (LABELS, token(labels_value([label]))))
        ])
        self.assertEqual(self.record.nodes(), (at,))
        self.assertEqual(self.record.scan([label]), (at,))

    def test_existing_record_accepts_labels_and_empty_content_counts(self):
        at, label = ident(4600, 1), ident(46, 1)
        self.write([(key(at, 'content'), b'')])
        self.assertEqual(self.record.nodes(), (at,))
        self.write([(key(at, LABELS), labels_value([label]))])
        self.assertEqual(self.record.scan([label]), (at,))

    def test_legacy_label_only_state_is_absent_from_record_views(self):
        at, label = ident(4700, 1), ident(47, 1)
        self.assertEqual(self.record.store.batch([], [(key(at, LABELS), labels_value([label]))]), Committed())
        self.assertEqual(self.record.parts([at]), [ABSENT])
        self.assertEqual(self.record.nodes(), ())
        self.assertEqual(self.record.scan([label]), ())

    def test_label_intersection_updates_and_other_handles(self):
        x, y = ident(5000, 1), ident(5000, 2)
        a, b, c, missing = (ident(1, n) for n in range(1, 5))
        other = self.provider.open_record()
        self.assertEqual(other.scan([b]), ())
        self.write([(key(x, 'content'), b''), (key(x, LABELS), labels_value([a, b, c])),
                    (key(y, 'content'), b''), (key(y, LABELS), labels_value([b]))])
        for subset in ([a], [b, c], [a, b, c], [c, a]):
            self.assertEqual(other.scan(subset), (x,))
        self.assertEqual(other.scan([b]), (x, y))
        self.assertEqual(other.scan([a, missing]), ())
        self.write([(key(x, LABELS), labels_value([b]))])
        self.assertEqual(other.scan([a]), ())
        self.assertEqual(other.scan([b]), (x, y))
        other.drop_derived_structures()
        self.assertEqual(other.scan([b]), (x, y))

    def test_pagination_bounds_and_order(self):
        label = ident(9, 1)
        ids = sorted([ident(n // 4, n) for n in range(100)] + [ident(2**64 - 1, 1)])
        self.write([(key(at, 'content'), b'x') for at in ids] +
                   [(key(at, LABELS), labels_value([label])) for at in ids])
        for low, high in ((0, 0), (1, 10), (7, 24), (2**64 - 1, 2**64 - 1)):
            expected = tuple(at for at in ids if low <= int.from_bytes(at[:8], 'big') <= high)
            for descending in (False, True):
                ordered = expected[::-1] if descending else expected
                self.assertEqual(page_all(lambda **o: self.record.nodes(from_=low, to=high, **o), 3, descending), ordered)
                self.assertEqual(page_all(lambda **o: self.record.scan([label], from_=low, to=high, **o), 3, descending), ordered)

    def test_paging_keeps_existing_records_during_insertions(self):
        label = ident(9, 1)
        ids = tuple(ident(2 * n, n) for n in range(100))
        self.write([(key(at, 'content'), b'') for at in ids] +
                   [(key(at, LABELS), labels_value([label])) for at in ids])
        other = self.provider.open_record()
        for descending in (False, True):
            counter = [0]

            def call(**options):
                counter[0] += 1
                at = ident(2 * counter[0] - 1, 1000 + counter[0])
                self.assertEqual(other.batch([], [(key(at, 'content'), b''),
                                                   (key(at, LABELS), labels_value([label]))]), Committed())
                return self.record.scan([label], **options)

            seen = page_all(call, 7, descending)
            self.assertTrue(set(ids) <= set(seen))
            self.assertEqual(len(seen), len(set(seen)))
            self.assertEqual(seen, tuple(sorted(seen, reverse=descending)))

    def test_many_records_remain_visible_after_rebuilding_the_index(self):
        label = ident(3, 3)
        ids = tuple(ident(9000 + i // 7, i) for i in range(10000))
        self.write([(key(at, 'alpha'), i.to_bytes(4, 'big')) for i, at in enumerate(ids)] +
                   [(key(at, LABELS), labels_value([label])) for at in ids])
        self.assertEqual(self.record.scan([label]), ids)
        self.record.drop_derived_structures()
        self.assertEqual(self.record.nodes(), ids)
        self.assertEqual(self.record.scan([label]), ids)

    def test_invalid_inputs_report_their_declared_reason(self):
        at = ident(1, 1)
        cases = [
            (self.record.get([b'not a key']), errors.Bad.KEY),
            (self.record.batch([], [(b'not a key', b'x')]), errors.Bad.KEY),
            (self.record.batch([], [(key(at, LABELS), b'x')]), errors.Bad.LABELS),
            (self.record.parts([b'x']), errors.Bad.ID),
            (self.record.nodes(after=b'x'), errors.Bad.ID),
            (self.record.nodes(from_=-1), errors.Bad.INSTANT),
            (self.record.nodes(from_=5, to=2), errors.Bad.BOUNDS),
            (self.record.nodes(limit=0), errors.Bad.LIMIT),
            (self.record.scan([]), errors.Bad.ALL_OF),
        ]
        for answer, reason in cases:
            with self.subTest(reason=reason):
                self.assertEqual(answer, Refused(Refusal.MALFORMED, reason.summary()))

    def test_domain_key_charset_and_opaque_ids(self):
        at = bytes(16)
        for name in ('a', '0', 'a-b', 'z9-0a-b', 'a' * 64):
            self.write([(key(at, name), b'v')])
            self.assertEqual(self.record.get([key(at, name)]), [Found(b'v', token(b'v'))])
        for name in ('', 'A', 'aB', '-a', 'a-', 'a--b', 'a/b', 'a.b', 'a b', 'a' * 65, 'é'):
            answer = self.record.batch([], [(at + name.encode(), b'v')])
            self.assertEqual(answer.reason, Refusal.MALFORMED)
        legacy = bytes.fromhex('01a1d8d919c870a1b71d17600d329de3')
        self.write([(key(legacy, 'content'), b'v')])
        self.assertEqual(self.record.nodes(), (at, legacy))

    def test_snapshot_reads_never_show_partial_batch(self):
        at, label = ident(4000, 1), ident(7, 7)
        reader = self.provider.open_record()
        faults = []
        start = threading.Event()

        def write():
            start.wait()
            for n in range(500):
                data = n.to_bytes(4, 'big')
                answer = self.record.batch([], [(key(at, 'alpha'), data), (key(at, 'beta'), data),
                                                (key(at, LABELS), labels_value([label]))])
                if answer != Committed():
                    faults.append(answer)

        worker = threading.Thread(target=write)
        worker.start()
        start.set()
        try:
            while worker.is_alive():
                parts, = reader.parts([at])
                if parts is not ABSENT:
                    held = dict(parts)
                    if held.get('alpha') != held.get('beta') or LABELS not in held:
                        faults.append(parts)
        finally:
            worker.join()
        self.assertEqual(faults, [])

    def test_provider_failure_is_reported_without_mutation(self):
        class Failed:
            capabilities = frozenset({'atomic_batch'})

            def snapshot(self):
                raise OSError('unavailable')

        broken = record_module.Record.from_engine(Failed())
        at = ident(1, 1)
        self.assertIsInstance(broken.get([key(at, 'content')]), Unavailable)
        self.assertIsInstance(broken.batch([], [(key(at, 'content'), b'x')]), Unavailable)

    def test_provider_requires_atomic_writes(self):
        with self.assertRaises(ValueError):
            record_module.Record.from_engine(object())

    def test_needs_are_checked_when_binding(self):
        needs = record_module.Needs(capabilities=frozenset({entries.Capability.DURABLE}))
        with self.assertRaises(ValueError):
            self.provider.open_record(needs=needs)

    def test_close_releases_the_bound_engine(self):
        class Closing:
            capabilities = frozenset({'atomic_batch'})
            closed = False

            def close(self):
                self.closed = True

        engine = Closing()
        record_module.Record.from_engine(engine).close()
        self.assertTrue(engine.closed)


class SourceConventions(unittest.TestCase):
    def test_record_files_have_no_comments_or_docstrings(self):
        for path in (record_module.__file__, errors.__file__, __file__):
            source = Path(path).read_text(encoding='utf-8')
            comments = [t.start[0] for t in tokenize.generate_tokens(io.StringIO(source).readline)
                        if t.type == tokenize.COMMENT and t.start[0] > 2]
            documented = [n.lineno for n in ast.walk(ast.parse(source))
                          if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                          and ast.get_docstring(n, clean=False) is not None]
            self.assertEqual((comments, documented), ([], []))


if __name__ == '__main__':
    unittest.main()
