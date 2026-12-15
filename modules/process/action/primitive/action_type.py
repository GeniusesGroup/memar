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


class Operation_ActionType:
    """A mutable set of operation actions."""

    def __init__(self, value: Action = Action.None_) -> None:
        if not 0 <= int(value) < 1 << 64:
            raise ValueError('action mask must fit in 64 bits')
        self._value = Action(value)

    def Set(self, with_: Operation_ActionType) -> None:
        self._value = with_._value

    def Check(self, with_: Operation_ActionType) -> bool:
        return self._value & with_._value == with_._value

    def Combine(self, with_: Operation_ActionType) -> Operation_ActionType:
        return Operation_ActionType(self._value | with_._value)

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


Operation_ActionType_None = Operation_ActionType(Action.None_)
Operation_ActionType_Create = Operation_ActionType(Action.Create)
Operation_ActionType_Read = Operation_ActionType(Action.Read)
Operation_ActionType_Update = Operation_ActionType(Action.Update)
Operation_ActionType_Delete = Operation_ActionType(Action.Delete)
Operation_ActionType_List = Operation_ActionType(Action.List)
Operation_ActionType_Notify = Operation_ActionType(Action.Notify)
Operation_ActionType_Approve = Operation_ActionType(Action.Approve)
Operation_ActionType_All = Operation_ActionType(Action.All)
