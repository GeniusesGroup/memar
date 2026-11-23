#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
TIER = 'unit'
BUDGET_SECONDS = 20
SUBPROCESS_COUNT = 0
WRITES_FILES = True
WAITS_ON_CLOCK = False
import os
import unittest
from pathlib import Path
from unittest import mock
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _scratch import ScratchFolder, bundle

storage = bundle('services.storage')
cache_module = bundle('services.file_content_cache')

class DirectoryPathContract(ScratchFolder):

    def setUp(self) -> None:
        super().setUp()
        self.root_dir = storage.Storage_Directory(self.root / 'namespace')

    def test_relative_subpaths_normalize_without_leaving_the_namespace(self) -> None:
        file = self.root_dir.get_file_by_path(storage.URI_Path('nested/../child.txt'))
        self.assertEqual(file.resource_key(), os.path.normcase(os.path.abspath(self.root / 'namespace' / 'child.txt')))

    def test_backslash_is_a_name_character_not_a_path_separator(self) -> None:
        self.root_dir.ensure()
        file = self.root_dir.get_file_by_path(storage.URI_Path('folder\\child.txt'))
        file.replace_bytes(b'value')
        self.assertEqual(file.get_file_data(), b'value')
        self.assertEqual([str(path) for path, _ in self.root_dir.iter_files()], ['folder\\child.txt'])

    def test_absolute_and_escaping_paths_are_refused(self) -> None:
        for path in ('/outside.txt', '../outside.txt', 'nested/../../outside.txt'):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    self.root_dir.get_file_by_path(storage.URI_Path(path))
        for name in ('../outside.txt', 'nested/child.txt', ''):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    self.root_dir.file(name)

    def test_existing_symlink_cannot_escape_the_namespace(self) -> None:
        self.root_dir.ensure()
        outside = self.root / 'outside'
        outside.mkdir()
        (outside / 'secret.txt').write_text('secret')
        link = self.root / 'namespace' / 'outside-link'
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('this machine cannot create a directory symlink')
        with self.assertRaises(ValueError):
            self.root_dir.get_file_by_path(storage.URI_Path('outside-link/secret.txt'))
        with self.assertRaises(ValueError):
            self.root_dir.file('outside-link')
        with self.assertRaises(ValueError):
            self.root_dir.directory('outside-link')
        with self.assertRaises(ValueError):
            self.root_dir.file('outside-link').get_file_data()
        self.assertEqual(list(self.root_dir.iter_files()), [])

class AtomicWriteCacheCoherence(ScratchFolder):

    def test_hardlink_aliases_share_cached_content_and_revision(self) -> None:
        first_path = self.root / 'first.bin'
        alias_path = self.root / 'alias.bin'
        first_path.write_bytes(b'first')
        try:
            os.link(first_path, alias_path)
        except OSError:
            self.skipTest('this filesystem cannot create hard links')
        cache = cache_module.File_Content_Cache(max_bytes=1024)
        cache._watch = lambda _root: False
        first = storage.Storage_File(first_path, cache)
        alias = storage.Storage_File(alias_path, cache)
        original_read = Path.read_bytes
        reads = []

        def counted(path):
            reads.append(path)
            return original_read(path)

        with mock.patch.object(Path, 'read_bytes', counted):
            self.assertEqual(first.get_file_data(), b'first')
            self.assertEqual(alias.get_file_data(), b'first')
            self.assertEqual(len(reads), 1)
            alias_path.write_bytes(b'other')
            self.assertEqual(first.get_file_data(), b'other')
        self.assertEqual(len(reads), 2)

    def test_concurrent_same_size_write_cannot_be_cached_under_the_wrong_revision(self) -> None:
        path = self.root / 'body.bin'
        path.write_bytes(b'old')
        cache = cache_module.File_Content_Cache(max_bytes=1024)
        cache._watch = lambda _root: False
        file = storage.Storage_File(path, cache)
        original_replace = os.replace

        def replace_then_external_write(source, destination):
            original_replace(source, destination)
            destination = Path(destination)
            destination.write_bytes(b'out')
            held = destination.stat()
            os.utime(destination, ns=(held.st_atime_ns, held.st_mtime_ns + 5_000_000_000))

        with mock.patch.object(storage.os, 'replace', side_effect=replace_then_external_write):
            file.replace_bytes(b'new')

        self.assertEqual(file.get_file_data(), b'out')

if __name__ == '__main__':
    unittest.main(verbosity=2)
