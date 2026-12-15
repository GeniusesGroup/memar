# For license and copyright information please see the LEGAL file in the code repository
import unittest
from importlib import import_module

actions = import_module('modules.process.operation.primitive.action_type')


class ActionTypeTests(unittest.TestCase):
    def test_independent_actions_and_combination(self):
        values = [actions.Action.Create, actions.Action.Read, actions.Action.Update,
                  actions.Action.Delete, actions.Action.List, actions.Action.Notify, actions.Action.Approve]
        self.assertEqual([int(value) for value in values], [1, 2, 4, 8, 16, 32, 64])
        create = actions.Operation_ActionType(values[0])
        read = actions.Operation_ActionType(values[1])
        both = create.Combine(read)
        self.assertTrue(both.Check(create))
        self.assertTrue(both.Check(read))
        self.assertFalse(create.Check(both))
        self.assertEqual(both.String(), 'Create|Read')
        self.assertEqual(create.String(), 'Create')
        self.assertEqual(create.String('fa'), 'ایجاد کردن')
        self.assertEqual(both.String('fa'), 'ایجاد کردن|خواندن')

    def test_named_values_preserve_their_masks(self):
        names = ('None', 'Create', 'Read', 'Update', 'Delete', 'List', 'Notify', 'Approve', 'All')
        masks = (0, 1, 2, 4, 8, 16, 32, 64, (1 << 64) - 1)
        for name, mask in zip(names, masks, strict=True):
            self.assertEqual(int(getattr(actions, 'Operation_ActionType_' + name).GetValue()), mask)

    def test_set_replaces_and_all_contains_every_action(self):
        value = actions.Operation_ActionType(actions.Action.Create)
        value.Set(actions.Operation_ActionType(actions.Action.All))
        self.assertTrue(value.Check(actions.Operation_ActionType(actions.Action.Approve)))
        value.Set(actions.Operation_ActionType(actions.Action.None_))
        self.assertEqual(value.String(), 'None')
        self.assertFalse(value.Check(actions.Operation_ActionType(actions.Action.Read)))
        self.assertTrue(value.Check(actions.Operation_ActionType(actions.Action.None_)))


if __name__ == '__main__':
    unittest.main()
