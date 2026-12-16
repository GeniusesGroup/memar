#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
_span = import_module('modules.mind.language.text.primitive.text_span')
_link = import_module('modules.mind.language.text.primitive.text_link')
_errors = import_module('modules.mind.language.text.errors.structure')
Observer_Text_Span = _span.Observer_Text_Span
Text_Link = _link.Text_Link
Text_Error_Structure_Position = _errors.Text_Error_Structure_Position


class Observer_Text_Items:

    def __init__(self) -> None:
        self._items: list = []

    def GetItemCount(self) -> int:
        return len(self._items)

    def GetItemAt(self, position: int):
        return self._items[position]


class Mutator_Text_Items(Observer_Text_Items):

    def AppendItem(self, item) -> None:
        self._items.append(item)

    def InsertItem(self, position: int, item):
        if not 0 <= position <= len(self._items):
            return Text_Error_Structure_Position()
        self._items.insert(position, item)
        return None

    def ReplaceItem(self, position: int, item):
        if not 0 <= position < len(self._items):
            return Text_Error_Structure_Position()
        self._items[position] = item
        return None

    def RemoveItem(self, position: int):
        if not 0 <= position < len(self._items):
            return Text_Error_Structure_Position()
        del self._items[position]
        return None


class Text_Item(Observer_Text_Items, Observer_Text_Span):

    def __init__(self, name: str='', named: bool=False, value: str='') -> None:
        Observer_Text_Items.__init__(self)
        Observer_Text_Span.__init__(self)
        self._name = name
        self._named = named
        self._value = value
        self._links: list[tuple[Text_Link, int, int]] = []

    def GetItemName(self) -> tuple[str, bool]:
        return self._name, self._named

    def GetValue(self) -> str:
        return self._value

    def GetLinkCount(self) -> int:
        return len(self._links)

    def GetLinkAt(self, position: int) -> tuple[Text_Link, int, int]:
        return self._links[position]


class Mutator_Text_Item(Mutator_Text_Items):

    def SetItemName(self, name: str) -> None:
        self._name = name
        self._named = True

    def ClearItemName(self) -> None:
        self._name = ''
        self._named = False

    def SetValue(self, value: str) -> None:
        self._value = value
        self._links = []

    def AppendLink(self, link: Text_Link, start: int, end: int):
        if not 0 <= start <= end <= len(self._value):
            return Text_Error_Structure_Position()
        self._links.append((link, start, end))
        return None

    def RemoveLink(self, position: int):
        if not 0 <= position < len(self._links):
            return Text_Error_Structure_Position()
        del self._links[position]
        return None


class Text_Item_Editable(Text_Item, Mutator_Text_Item):

    def GetEditableItemAt(self, position: int) -> Text_Item_Editable:
        return self._items[position]
