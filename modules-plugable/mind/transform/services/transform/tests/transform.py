#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from importlib import import_module
import sys
import unittest
from pathlib import Path
TESTS = Path(__file__).resolve().parent
SCRIPTS = next(p for p in TESTS.parents if (p / 'modules-plugable').is_dir() and (p / 'bundles').is_dir()) / 'bundles' / 'memar'
sys.path.insert(0, str(SCRIPTS / 'services'))
sys.path.insert(1, str(SCRIPTS))
sys.path.insert(2, str(SCRIPTS.parent.parent))
sys.dont_write_bytecode = True
BUDGET_SECONDS = 5
_m = import_module('modules-plugable.mind.transform.services.transform.transform')
BagItem = _m.BagItem
transform = _m.transform
NEED_MORE = _m.NEED_MORE_KIND
REPLY_TO = _m.EDGE_REPLY_TO


class Transform(unittest.TestCase):

    def test_complete_bag_yields_answer_with_reply_to_and_provenance(self) -> None:
        bag = (
            BagItem('q1', 'What is the count?'),
            BagItem('a1', 'The count is 3.'),
        )
        result = transform(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='cursor',
            complete=True,
        )
        self.assertEqual(len(result.contents), 1)
        out = result.contents[0]
        self.assertNotEqual(out.kind, NEED_MORE)
        self.assertIn('3', out.text)
        self.assertEqual(result.edges[0].edge, REPLY_TO)
        self.assertEqual(result.edges[0].to_id, 'q1')
        self.assertEqual(out.provenance.adaptor, 'cursor')
        self.assertNotEqual(out.provenance.user_id, 'cursor')
        self.assertEqual(out.provenance.bag_content_ids, ('q1', 'a1'))

    def test_incomplete_bag_yields_need_more_not_parametric_fill(self) -> None:
        bag = (BagItem('q1', 'What is the count?'),)
        result = transform(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='cli',
            complete=False,
            missing=('the count Content',),
        )
        self.assertEqual(len(result.contents), 1)
        out = result.contents[0]
        self.assertEqual(out.kind, NEED_MORE)
        self.assertIn('Need: the count Content', out.text)
        self.assertFalse(result.contents[0].text.startswith('The count is'))

    def test_no_session_or_chat_role_surface(self) -> None:
        names = set(dir(_m))
        for forbidden in ('ChatSession', 'messages', 'tool_calls', 'system_prompt'):
            self.assertNotIn(forbidden, names)

    def test_multi_ask_one_frame_yields_several_outs(self) -> None:
        bag = (
            BagItem('frame1', '[cctv frame bytes]'),
            BagItem('ask-count', 'Count'),
            BagItem('ask-goods', 'Detect'),
            BagItem('ask-heat', 'Count'),
            BagItem('concept-human', 'human'),
            BagItem('concept-goods', 'goods carried'),
        )
        result = transform(
            bag,
            family='acme-vision',
            model_version='1',
            adaptor='test',
            complete=True,
            answers=(
                ('ask-count', 'humans: 3', 'message'),
                ('ask-goods', 'goods: bag, bottle', 'message'),
                ('ask-heat', 'density-points: (1,2),(3,4),(5,1)', 'message'),
            ),
        )
        self.assertEqual(len(result.contents), 3)
        self.assertEqual([e.to_id for e in result.edges], ['ask-count', 'ask-goods', 'ask-heat'])
        self.assertTrue(all(c.provenance.bag_content_ids[0] == 'frame1' for c in result.contents))

    def test_callable_port_supplies_answer(self) -> None:
        bag = (BagItem('q1', 'What is the count?'),)

        def call(items):
            self.assertEqual([item.content_id for item in items], ['q1'])
            return _m.ModelCallResult(text='count=7\n', kind='message')

        result = transform(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='cli',
            call=call,
        )
        self.assertEqual(result.contents[0].text, 'count=7\n')
        self.assertNotEqual(result.contents[0].kind, NEED_MORE)

    def test_callable_port_may_emit_need_more(self) -> None:
        bag = (BagItem('q1', 'What is the count?'),)

        def call(_items):
            return _m.ModelCallResult(complete=False, missing=('the count Content',), text='')

        result = transform(
            bag,
            family='acme-writer',
            model_version='1',
            adaptor='cli',
            call=call,
        )
        self.assertEqual(result.contents[0].kind, NEED_MORE)
        self.assertIn('Need: the count Content', result.contents[0].text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
