#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from importlib import import_module
from pathlib import Path
import sys
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
ROOT = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir())
for p in (ROOT, ROOT / 'bundles' / 'memar', ROOT / 'bundles' / 'memar' / 'services'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
sys.dont_write_bytecode = True

_cc = import_module('modules-plugable.mind.learning.services.capability_cache.capability_cache')
CapabilityPackSpec = _cc.CapabilityPackSpec
compile_capability_pack = _cc.compile_capability_pack
resolve_compiled_capability = _cc.resolve_compiled_capability
invalidate_compiled_capability = _cc.invalidate_compiled_capability


class CapabilityCacheTests(unittest.TestCase):

    def test_compile_once_cache_hit_and_stale_detection_on_source_edit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec_file = root / 'modules' / 'mind' / 'language' / 'khayyam.md'
            rule_file = root / 'modules' / 'mind' / 'language' / 'rules' / 'syntax' / 'syntax.md'
            spec_file.parent.mkdir(parents=True, exist_ok=True)
            rule_file.parent.mkdir(parents=True, exist_ok=True)
            spec_file.write_text('# Khayyam Language\n## Grammar\nTyped declarations.\n', encoding='utf-8')
            rule_file.write_text('# Syntax Rule\n## The rule\nNo inline slash comments.\n', encoding='utf-8')

            cache_path = root / 'cache.json'
            spec = CapabilityPackSpec(
                pack_id='lang:khayyam',
                kind='language',
                target_identifier='language:khayyam',
                content_paths=('modules/mind/language/khayyam.md',),
                rule_paths=('modules/mind/language/rules/syntax/syntax.md',),
                validator_service='memar_khayyam_validate',
            )

            art1, hit1 = compile_capability_pack(root, spec, substrate='attention-v1', cache_path=cache_path)
            self.assertFalse(hit1)
            self.assertEqual(art1.compiled_index['source_count'], 2)

            # Second compile with unchanged sources is an instant cache hit
            art2, hit2 = compile_capability_pack(root, spec, substrate='attention-v1', cache_path=cache_path)
            self.assertTrue(hit2)
            self.assertEqual(art1.artifact_id, art2.artifact_id)

            # Fast O(1) resolve succeeds while sources are unchanged
            resolved = resolve_compiled_capability(root, 'lang:khayyam', substrate='attention-v1', cache_path=cache_path)
            self.assertIsNotNone(resolved)
            self.assertEqual(resolved.normative_mark, art1.normative_mark)

            # Editing an underlying rule automatically makes the cached artifact stale
            rule_file.write_text('# Syntax Rule\n## The rule\nUpdated grammar constraint.\n', encoding='utf-8')
            stale = resolve_compiled_capability(root, 'lang:khayyam', substrate='attention-v1', cache_path=cache_path)
            self.assertIsNone(stale)

            # Recompiling refreshes the artifact with a new Normative_Mark
            art3, hit3 = compile_capability_pack(root, spec, substrate='attention-v1', cache_path=cache_path)
            self.assertFalse(hit3)
            self.assertNotEqual(art3.normative_mark, art1.normative_mark)

    def test_operational_skill_pack_with_command_timeline_and_invalidation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            practice = root / 'practices' / 'car_driving.md'
            practice.parent.mkdir(parents=True, exist_ok=True)
            practice.write_text('# Car Driving Practice\n## Steering Control\nEmit steering angle commands.\n', encoding='utf-8')

            cache_path = root / 'cache.json'
            spec = CapabilityPackSpec(
                pack_id='skill:car-driving',
                kind='skill',
                target_identifier='skill:car-driving',
                content_paths=('practices/car_driving.md',),
                validator_service='vehicle_safety_validator',
                command_timeline='timeline:vehicle-actuators',
            )
            art, hit = compile_capability_pack(root, spec, substrate='motor-controller', cache_path=cache_path)
            self.assertFalse(hit)
            self.assertEqual(art.command_timeline, 'timeline:vehicle-actuators')
            self.assertEqual(art.kind, 'skill')

            removed = invalidate_compiled_capability(root, 'skill:car-driving', cache_path=cache_path)
            self.assertEqual(removed, 1)
            self.assertIsNone(resolve_compiled_capability(root, 'skill:car-driving', substrate='motor-controller', cache_path=cache_path))

    def test_at_sign_in_pack_id_and_leading_slash_paths_have_no_collision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = root / 'modules' / 'mind' / 'demo.md'
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text('# Demo\n', encoding='utf-8')
            cache_path = root / 'cache.json'

            s1 = CapabilityPackSpec(pack_id='a@b', kind='skill', target_identifier='t1', content_paths=('/modules/mind/demo.md',))
            s2 = CapabilityPackSpec(pack_id='a', kind='skill', target_identifier='t2', content_paths=('modules/mind/demo.md',))
            art1, _ = compile_capability_pack(root, s1, substrate='c', cache_path=cache_path)
            art2, _ = compile_capability_pack(root, s2, substrate='b@c', cache_path=cache_path)
            self.assertEqual(art1.compiled_index['source_count'], 1)
            self.assertGreater(art1.compiled_index['source_bytes'], 0)
            self.assertNotEqual(art1.artifact_id, art2.artifact_id)

            removed = invalidate_compiled_capability(root, 'a', cache_path=cache_path)
            self.assertEqual(removed, 1)
            self.assertIsNotNone(resolve_compiled_capability(root, 'a@b', substrate='c', cache_path=cache_path))
            self.assertIsNone(resolve_compiled_capability(root, 'a', substrate='b@c', cache_path=cache_path))


if __name__ == '__main__':
    unittest.main(verbosity=2)
