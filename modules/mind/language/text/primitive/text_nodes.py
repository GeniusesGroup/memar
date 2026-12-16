#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from importlib import import_module
_item = import_module('modules.mind.language.text.primitive.text_item')
_section = import_module('modules.mind.language.text.primitive.text_section')
Text_Item_Editable = _item.Text_Item_Editable
Text_Section_Editable = _section.Text_Section_Editable


class Text_Nodes:

    def MakeItem(self, name: str, named: bool, value: str) -> Text_Item_Editable:
        return Text_Item_Editable(name, named, value)

    def MakeSection(self, level: int, title: str, titled: bool) -> Text_Section_Editable:
        return Text_Section_Editable(level, title, titled)
