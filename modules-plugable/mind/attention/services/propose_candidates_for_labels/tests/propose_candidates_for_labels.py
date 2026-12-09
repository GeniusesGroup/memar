#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

import unittest
from importlib import import_module

_mod = import_module(
    'modules-plugable.mind.attention.services.propose_candidates_for_labels.propose_candidates_for_labels'
)
BooleanCombinator = _mod.BooleanCombinator
CandidateProposalGraph = _mod.CandidateProposalGraph
ConditionClause = _mod.ConditionClause
ProposedCandidate = _mod.ProposedCandidate
propose_candidates_for_labels = _mod.propose_candidates_for_labels
compile_attention_rule_from_miss = _mod.compile_attention_rule_from_miss


class ProposeCandidatesForLabelsTests(unittest.TestCase):
    def test_compound_xy_vs_xyz_rules(self) -> None:
        g = CandidateProposalGraph()
        g.index_entity_label('lbl:rule-pack-a', 'rule:a1', 'type:rule')
        g.index_entity_label('lbl:rule-pack-a', 'content:c1', 'type:content')
        g.index_entity_label('lbl:rule-pack-b', 'rule:b1', 'type:rule')

        # Rule 1: x AND y -> propose lbl:rule-pack-a scoped to type:rule
        g.add_rule_requires_condition('rule:xy', ConditionClause('c:xy', BooleanCombinator.ALL))
        g.add_condition_requires_label('c:xy', 'lbl:x')
        g.add_condition_requires_label('c:xy', 'lbl:y')
        g.add_rule_proposes_label('rule:xy', 'lbl:rule-pack-a')
        g.add_rule_scopes_type('rule:xy', 'type:rule')

        # Rule 2: (x AND y) AND z -> propose lbl:rule-pack-b
        g.add_rule_requires_condition('rule:xyz', ConditionClause('c:xyz', BooleanCombinator.ALL))
        g.add_condition_requires_label('c:xyz', 'lbl:z')
        g.add_condition_includes_condition('c:xyz', ConditionClause('c:xy-nested', BooleanCombinator.ALL))
        g.add_condition_requires_label('c:xy-nested', 'lbl:x')
        g.add_condition_requires_label('c:xy-nested', 'lbl:y')
        g.add_rule_proposes_label('rule:xyz', 'lbl:rule-pack-b')

        # Only x -> nothing fires
        self.assertEqual(propose_candidates_for_labels(g, ['lbl:x']).candidates, ())

        # x AND y -> only Rule 1 fires, scoped to type:rule (content:c1 excluded by Rule_Scopes_Type!)
        xy = propose_candidates_for_labels(g, ['lbl:x', 'lbl:y'])
        self.assertEqual(xy.candidates, (ProposedCandidate('rule:a1', 'type:rule'),))

        # x AND y AND z -> both Rule 1 and Rule 2 fire
        xyz = propose_candidates_for_labels(g, ['lbl:x', 'lbl:y', 'lbl:z'])
        self.assertEqual(
            xyz.candidates,
            (
                ProposedCandidate('rule:a1', 'type:rule'),
                ProposedCandidate('rule:b1', 'type:rule'),
            ),
        )

    def test_any_and_none_exclusion_and_pagination(self) -> None:
        g = CandidateProposalGraph()
        # Rule: (Any(khayyam, python)) AND (None(legacy_skip)) -> pin 3 identifiers
        g.add_rule_requires_condition('rule:lang', ConditionClause('c:root', BooleanCombinator.ALL))
        g.add_condition_includes_condition('c:root', ConditionClause('c:any-lang', BooleanCombinator.ANY))
        g.add_condition_requires_label('c:any-lang', 'lbl:khayyam')
        g.add_condition_requires_label('c:any-lang', 'lbl:python')
        g.add_condition_includes_condition('c:root', ConditionClause('c:no-skip', BooleanCombinator.NONE))
        g.add_condition_requires_label('c:no-skip', 'lbl:legacy_skip')
        g.add_rule_proposes_identifier('rule:lang', 'mod:khayyam-rules', 'type:module')
        g.add_rule_proposes_identifier('rule:lang', 'pack:khayyam-v1', 'type:capability_pack')
        g.add_rule_proposes_identifier('rule:lang', 'rule:service-contract', 'type:rule')

        # Exclusion label suppresses rule
        suppressed = propose_candidates_for_labels(g, ['lbl:khayyam', 'lbl:legacy_skip'])
        self.assertEqual(suppressed.candidates, ())

        # Paginated output (limit=2)
        p1 = propose_candidates_for_labels(g, ['lbl:khayyam'], limit=2)
        self.assertEqual(len(p1.candidates), 2)
        self.assertEqual(p1.next_cursor, '2')
        p2 = propose_candidates_for_labels(g, ['lbl:khayyam'], cursor=p1.next_cursor, limit=2)
        self.assertEqual(len(p2.candidates), 1)
        self.assertIsNone(p2.next_cursor)

    def test_cycle_refused(self) -> None:
        g = CandidateProposalGraph()
        g.add_rule_requires_condition('rule:r', ConditionClause('c:a', BooleanCombinator.ALL))
        g.add_condition_includes_condition('c:a', ConditionClause('c:b', BooleanCombinator.ALL))
        with self.assertRaises(ValueError):
            g.add_condition_includes_condition('c:b', ConditionClause('c:a', BooleanCombinator.ALL))

    def test_compile_attention_rule_from_miss_dynamic_learning(self) -> None:
        g = CandidateProposalGraph()
        # Before miss compilation: driving + truck produces nothing
        self.assertEqual(propose_candidates_for_labels(g, ['lbl:driving', 'lbl:truck']).candidates, ())

        # System dynamically compiles Need_More_Material miss into Attention Graph edges (zero weight update!)
        compile_attention_rule_from_miss(
            g,
            rule_id='rule:learned-truck-driving',
            clause_id='c:learned-truck',
            input_labels=['lbl:driving', 'lbl:truck'],
            resolved_identifiers=[
                ProposedCandidate('pack:truck-driving-v1', 'type:capability_pack'),
                ProposedCandidate('timeline:vehicle-control', 'type:timeline'),
            ],
        )

        # Next pass surfaces both compiled capability pack & target command timeline mechanically!
        page = propose_candidates_for_labels(g, ['lbl:driving', 'lbl:truck'])
        self.assertEqual(
            page.candidates,
            (
                ProposedCandidate('pack:truck-driving-v1', 'type:capability_pack'),
                ProposedCandidate('timeline:vehicle-control', 'type:timeline'),
            ),
        )


if __name__ == '__main__':
    unittest.main()
