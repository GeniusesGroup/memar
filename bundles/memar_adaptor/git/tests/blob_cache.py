#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from secrets import token_hex
from importlib import import_module
import subprocess
import sys
import unittest
from pathlib import Path
TIER = 'unit'
BUDGET_SECONDS = 20
SUBPROCESS_COUNT = 0
WRITES_FILES = False
WAITS_ON_CLOCK = False
ROOT = next(path for path in Path(__file__).resolve().parents if path.name == 'bundles').parent
sys.path.insert(0, str(ROOT / 'bundles' / 'memar' / 'services'))
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
cache_module = import_module('bundles.memar_adaptor.git.services._blob_cache')
branch = import_module('bundles.memar_adaptor.git.services.branch')
git_adapter = import_module('bundles.memar_adaptor.git.git')

class BlobContentCache(unittest.TestCase):

    def setUp(self) -> None:
        self.cache = cache_module.BlobContentCache(max_bytes=600)

    def test_repeated_blob_reads_use_the_cached_content(self) -> None:
        loads = []

        def load(ids):
            loads.append(tuple(ids))
            return {oid: oid.encode('ascii') for oid in ids}

        first = self.cache.read('repo', ['a', 'b'], load)
        second = self.cache.read('repo', ['a', 'b'], load)

        self.assertEqual(first, {'a': b'a', 'b': b'b'})
        self.assertEqual(second, first)
        self.assertEqual(loads, [('a', 'b')])

    def test_least_recently_used_content_is_evicted_to_stay_within_the_byte_limit(self) -> None:
        self.cache.put('repo', 'a', b'a' * 32)
        self.cache.put('repo', 'b', b'b' * 32)
        self.cache.get('repo', 'a')
        self.cache.put('repo', 'c', b'c' * 32)

        self.assertEqual(self.cache.get('repo', 'a'), b'a' * 32)
        self.assertIsNone(self.cache.get('repo', 'b'))
        self.assertEqual(self.cache.get('repo', 'c'), b'c' * 32)
        self.assertLessEqual(self.cache.bytes_held, 600)

    def test_oversized_and_missing_blobs_are_not_retained(self) -> None:
        self.cache.put('repo', 'large', b'x' * 700)
        self.assertIsNone(self.cache.get('repo', 'large'))

        loads = []

        def missing(ids):
            loads.append(tuple(ids))
            return {}

        self.assertEqual(self.cache.read('repo', ['missing'], missing), {})
        self.assertEqual(self.cache.read('repo', ['missing'], missing), {})
        self.assertEqual(loads, [('missing',), ('missing',)])

    def test_entries_are_scoped_to_the_repository(self) -> None:
        self.cache.put('repo-a', 'same-oid', b'a')
        self.cache.put('repo-b', 'same-oid', b'b')

        self.assertEqual(self.cache.get('repo-a', 'same-oid'), b'a')
        self.assertEqual(self.cache.get('repo-b', 'same-oid'), b'b')

    def test_empty_blob_is_cached(self) -> None:
        loads = []

        def load(ids):
            loads.append(tuple(ids))
            return {oid: b'' for oid in ids}

        self.assertEqual(self.cache.read('repo', ['empty'], load), {'empty': b''})
        self.assertEqual(self.cache.read('repo', ['empty'], load), {'empty': b''})
        self.assertEqual(loads, [('empty',)])

class RecordReads(unittest.TestCase):

    def test_each_read_observes_the_current_blob_and_skips_cached_content_fetches(self) -> None:
        project = Path(f'project-{token_hex(16)}')
        task_id = '20261122-T000000Z-1'
        relative = 'content.00001.md'
        state = {'oid': 'a' * 40, 'data': b'first'}
        commands = []
        original = branch._git

        def fake_git(_project, args, data=None):
            command = args[0]
            commands.append(command)
            if command == 'rev-parse':
                return subprocess.CompletedProcess(args, 0, b'present\n', b'')
            if command == 'ls-tree':
                path = f'.agents/tasks/{task_id}/{relative}'
                result = f'100644 blob {state["oid"]}\t{path}\0'.encode('utf-8')
                return subprocess.CompletedProcess(args, 0, result, b'')
            if command == 'cat-file':
                requested = data.decode('ascii').strip().splitlines()
                result = b''.join(
                    f'{oid} blob {len(state["data"])}\n'.encode('ascii')
                    + state['data'] + b'\n'
                    for oid in requested
                )
                return subprocess.CompletedProcess(args, 0, result, b'')
            self.fail(f'unexpected Git command: {args}')

        branch._git = fake_git
        try:
            first = branch.read_many(project, task_id, [relative])
            commands.clear()
            second = branch.read_many(project, task_id, [relative])
            hot_commands = tuple(commands)
            state.update(oid='b' * 40, data=b'second')
            commands.clear()
            changed = branch.read_many(project, task_id, [relative])
            changed_commands = tuple(commands)
        finally:
            branch._git = original

        self.assertEqual(first, {relative: b'first'})
        self.assertEqual(second, first)
        self.assertNotIn('cat-file', hot_commands)
        self.assertEqual(changed, {relative: b'second'})
        self.assertIn('cat-file', changed_commands)

    def test_git_store_reads_repeated_blob_bytes_once(self) -> None:
        medium = object.__new__(git_adapter._Medium)
        medium.git_dir = Path(f'objects-{token_hex(16)}')
        medium.repository = Path(f'repository-{token_hex(16)}')
        blob_id = 'c' * 40
        medium.blobs = {b'address': blob_id}
        medium.tokens = {}
        reads = []

        def contents(ids):
            reads.append(tuple(ids))
            return [b'content' for _ in ids]

        medium.contents = contents
        token_calls = []
        original_token = git_adapter.token
        git_adapter.token = lambda data: (token_calls.append(data), b'token')[1]
        try:
            first = medium.read([b'address'])
            second = medium.read([b'address'])
        finally:
            git_adapter.token = original_token

        self.assertEqual(first, second)
        self.assertEqual(reads, [(blob_id,)])
        self.assertEqual(token_calls, [b'content'])

if __name__ == '__main__':
    unittest.main(verbosity=2)
