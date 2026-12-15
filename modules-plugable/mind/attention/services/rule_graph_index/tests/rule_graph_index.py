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

_rgi = import_module('modules-plugable.mind.attention.services.rule_graph_index.rule_graph_index')
_rd = import_module('modules-plugable.mind.attention.widgets.rule_delivery.rule_delivery')
_prop = import_module('modules-plugable.mind.attention.services.propose_candidates_for_labels.propose_candidates_for_labels')
_fr = import_module('modules.process.rule.services.find-rules.find_rules')


class _StubFind:

    def __init__(self, hits):
        self._hits = hits

    def Invoke(self, subject: str, topics: list[str], most: int):
        return list(self._hits)[:most]


class RuleGraphIndexTests(unittest.TestCase):

    def test_indexes_live_rule_documents_and_proposes_by_subject(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rule_a = root / 'modules' / 'mind' / 'attention' / 'rules' / 'clean-attention' / 'clean-attention.md'
            rule_b = root / 'modules' / 'knowledge' / 'text' / 'rules' / 'utf8-clean' / 'utf8-clean.md'
            rule_a.parent.mkdir(parents=True, exist_ok=True)
            rule_b.parent.mkdir(parents=True, exist_ok=True)
            rule_a.write_text('# Clean Attention\n## Why it exists\nKeep attention graph-driven.\n', encoding='utf-8')
            rule_b.write_text('# UTF8 Clean\n## Why it exists\nKeep text encoding strict.\n', encoding='utf-8')

            learned = root / 'learned.json'
            page, matched = _rgi.propose_rules_for_subject(
                root,
                'Update attention rule proposals',
                learned_rules_path=learned,
            )
            self.assertIn('attention', matched)
            ids = [c.identifier for c in page.candidates]
            self.assertIn('modules/mind/attention/rules/clean-attention/clean-attention.md', ids)
            self.assertNotIn('modules/knowledge/text/rules/utf8-clean/utf8-clean.md', ids)

    def test_compile_attention_rule_from_miss_persists_and_fires_on_next_query(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            learned = root / 'learned.json'
            _rgi.record_attention_rule_from_miss(
                learned,
                rule_id='miss:khayyam-service',
                input_labels=('khayyam', 'service'),
                resolved_identifiers=(
                    _prop.ProposedCandidate('modules/process/service/rules/service-contract/service-contract.md', 'rule'),
                ),
            )
            page_miss, _ = _rgi.propose_rules_for_subject(root, 'Only khayyam', learned_rules_path=learned)
            self.assertEqual(page_miss.candidates, ())

            page_hit, _ = _rgi.propose_rules_for_subject(root, 'Khayyam service design', learned_rules_path=learned)
            self.assertEqual(
                [c.identifier for c in page_hit.candidates],
                ['modules/process/service/rules/service-contract/service-contract.md'],
            )

    def test_rule_delivery_prioritizes_graph_candidates_and_deduplicates_lexical_supplement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rule_a = root / 'modules' / 'mind' / 'attention' / 'rules' / 'clean-attention' / 'clean-attention.md'
            rule_a.parent.mkdir(parents=True, exist_ok=True)
            rule_a.write_text('# Clean Attention\n## Why it exists\nGraph rules first.\n', encoding='utf-8')

            lexical = _StubFind([
                _fr.RuleHit('modules/mind/attention/rules/clean-attention/clean-attention.md', 'why-it-exists', 'Lexical dup.'),
                _fr.RuleHit('modules/other/rules/extra/extra.md', 'the-rule', 'Lexical supplement.'),
            ])

            def proposer(subject: str, titles: tuple[str, ...], limit: int):
                page, _ = _rgi.propose_rules_for_subject(root, subject, declared_labels=titles, learned_rules_path=root / 'none.json', limit=limit)
                return page.candidates

            delivery = _rd.RuleDelivery(lexical, lambda: ('attention',), graph_proposer=proposer, root=root)
            hits = delivery.for_subject('attention proposal')
            self.assertEqual(len(hits), 2)
            self.assertEqual(hits[0].document, 'modules/mind/attention/rules/clean-attention/clean-attention.md')
            self.assertTrue(hits[0].why.startswith('[graph]'))
            self.assertEqual(hits[1].document, 'modules/other/rules/extra/extra.md')

    def test_cache_key_distinguishes_declared_labels(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rule = root / 'modules' / 'other' / 'rules' / 'r' / 'r.md'
            rule.parent.mkdir(parents=True, exist_ok=True)
            rule.write_text('---\nLabels: SpecialTag\n---\n# R\n', encoding='utf-8')
            learned = root / 'learned.json'

            _, known_empty = _rgi.build_rule_graph(root, learned_rules_path=learned, declared_labels=())
            self.assertNotIn('specialtag', known_empty)
            _, known_with = _rgi.build_rule_graph(root, learned_rules_path=learned, declared_labels=('SpecialTag',))
            self.assertIn('specialtag', known_with)


if __name__ == '__main__':
    unittest.main(verbosity=2)
