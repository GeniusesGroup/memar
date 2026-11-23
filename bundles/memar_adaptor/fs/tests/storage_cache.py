#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'system'
BUDGET_SECONDS = 30
SUBPROCESS_COUNT = 0
WRITES_FILES = True
WAITS_ON_CLOCK = True
import os
import sys
import time
import unittest
from unittest import mock
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _scratch import ScratchFolder, bundle

storage = bundle('services.storage')
cache_module = bundle('services.file_content_cache')

class StorageFileCache(ScratchFolder):

    def setUp(self) -> None:
        super().setUp()
        self.cache = cache_module.File_Content_Cache(max_bytes=600)
        self.path = self.root / 'body.bin'
        self.file = storage.Storage_File(self.path, self.cache)

    def test_repeated_reads_reuse_bytes_until_file_metadata_changes(self) -> None:
        self.path.write_bytes(b'first')
        original = Path.read_bytes
        reads = []
        def counted(path):
            reads.append(path)
            return original(path)
        with mock.patch.object(Path, 'read_bytes', counted):
            self.assertEqual(self.file.get_file_data(), b'first')
            self.assertEqual(self.file.get_file_data(), b'first')
        self.assertEqual(len(reads), 1)
        old = self.path.stat()
        self.path.write_bytes(b'second')
        os.utime(self.path, ns=(old.st_atime_ns, old.st_mtime_ns + 5_000_000_000))
        self.assertEqual(self.file.get_file_data(), b'second')

    def test_adapter_replace_keeps_the_cached_value_coherent(self) -> None:
        self.path.write_bytes(b'old')
        self.assertEqual(self.file.get_file_data(), b'old')
        self.file.replace_bytes(b'new')
        self.assertEqual(self.file.get_file_data(), b'new')

    def test_failed_atomic_replace_preserves_the_old_file(self) -> None:
        self.path.write_bytes(b'old')
        with mock.patch.object(storage.os, 'replace', side_effect=PermissionError('busy')):
            with self.assertRaises(PermissionError):
                self.file.replace_bytes(b'new')
        self.assertEqual(self.path.read_bytes(), b'old')

    def test_delete_does_not_return_a_cached_value(self) -> None:
        self.path.write_bytes(b'old')
        self.assertEqual(self.file.get_file_data(), b'old')
        self.file.delete()
        self.assertFalse(self.file.exists())
        with self.assertRaises(FileNotFoundError):
            self.file.get_file_data()

    def test_cache_rejects_oversized_data_and_evicts_to_its_byte_limit(self) -> None:
        one = storage.Storage_File(self.root / 'one', self.cache)
        two = storage.Storage_File(self.root / 'two', self.cache)
        large = storage.Storage_File(self.root / 'large', self.cache)
        one.replace_bytes(b'a' * 200)
        two.replace_bytes(b'b' * 200)
        large.replace_bytes(b'c' * 601)
        original = Path.read_bytes
        reads = []
        def counted(path):
            reads.append(path)
            return original(path)
        with mock.patch.object(Path, 'read_bytes', counted):
            one.get_file_data()
            two.get_file_data()
            self.assertLessEqual(self.cache.size_bytes, self.cache.max_bytes)
            one.get_file_data()
            large.get_file_data()
            retained = self.cache.size_bytes
            self.assertEqual(large.get_file_data(), b'c' * 601)
            self.assertEqual(self.cache.size_bytes, retained)
        self.assertEqual(len(reads), 5)

    def test_explicit_host_change_and_overflow_clear_cached_values(self) -> None:
        self.path.write_bytes(b'old')
        self.file.get_file_data()
        previous = self.path.stat()
        self.path.write_bytes(b'new')
        os.utime(self.path, ns=(previous.st_atime_ns, previous.st_mtime_ns))
        self.cache.invalidate(self.path)
        self.assertEqual(self.file.get_file_data(), b'new')
        self.cache.invalidate_all()
        self.assertEqual(self.cache.size_bytes, 0)

    @unittest.skipUnless(os.name == 'nt', 'Windows directory notifications are host-specific')
    def test_host_change_event_invalidates_even_when_metadata_is_preserved(self) -> None:
        self.path.write_bytes(b'old')
        self.assertEqual(self.file.get_file_data(), b'old')
        previous = self.path.stat()
        self.path.write_bytes(b'new')
        os.utime(self.path, ns=(previous.st_atime_ns, previous.st_mtime_ns))
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if self.file.get_file_data() == b'new':
                break
            time.sleep(0.02)
        self.assertEqual(self.file.get_file_data(), b'new')

if __name__ == '__main__':
    unittest.main(verbosity=2)
