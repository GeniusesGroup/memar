# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from enum import IntFlag


class Action(IntFlag):
    None_ = 0
    Create = 1 << 0
    Read = 1 << 1
    Update = 1 << 2
    Delete = 1 << 3
    List = 1 << 4
    Notify = 1 << 5
    Approve = 1 << 6
    All = (1 << 64) - 1


_ACTIONS = (Action.None_, Action.Create, Action.Read, Action.Update, Action.Delete,
            Action.List, Action.Notify, Action.Approve, Action.All)
_NAMES = {
    'en': dict(zip(_ACTIONS, ('None', 'Create', 'Read', 'Update', 'Delete', 'List', 'Notify', 'Approve', 'All'), strict=True)),
    'fa': dict(zip(_ACTIONS, ('هیچ کدام', 'ایجاد کردن', 'خواندن', 'بروزرسانی', 'حذف', 'فهرست', 'اطلاع‌رسانی', 'تأیید', 'همه'), strict=True)),
}


class ActionType:
    """A mutable set of operation actions."""

    def __init__(self, value: Action = Action.None_) -> None:
        if not 0 <= int(value) < 1 << 64:
            raise ValueError('action mask must fit in 64 bits')
        self._value = Action(value)

    def Set(self, with_: ActionType) -> None:
        self._value = with_._value

    def Check(self, with_: ActionType) -> bool:
        return self._value & with_._value == with_._value

    def Combine(self, with_: ActionType) -> ActionType:
        return ActionType(self._value | with_._value)

    def String(self, language: str = 'en') -> str:
        if language not in _NAMES:
            raise ValueError(f'unsupported action language: {language}')
        names_by_action = _NAMES[language]
        if self._value == Action.None_:
            return names_by_action[Action.None_]
        if self._value == Action.All:
            return names_by_action[Action.All]
        names = [names_by_action[action] for action in Action if self._value & action]
        known = sum(int(action) for action in Action)
        extra = int(self._value) & ~known
        if extra:
            names.append(hex(extra))
        return '|'.join(names)

    def GetValue(self) -> Action:
        return self._value


ActionType_None = ActionType(Action.None_)
ActionType_Create = ActionType(Action.Create)
ActionType_Read = ActionType(Action.Read)
ActionType_Update = ActionType(Action.Update)
ActionType_Delete = ActionType(Action.Delete)
ActionType_List = ActionType(Action.List)
ActionType_Notify = ActionType(Action.Notify)
ActionType_Approve = ActionType(Action.Approve)
ActionType_All = ActionType(Action.All)
