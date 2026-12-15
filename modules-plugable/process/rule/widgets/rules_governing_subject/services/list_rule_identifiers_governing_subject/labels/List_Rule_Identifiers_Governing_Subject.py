#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.knowledge.label.primitive.declared_label import DeclaredLabel


class Label_List_Rule_Identifiers_Governing_Subject(DeclaredLabel):
    title = 'list_rule_identifiers_governing_subject'
    id = '5bc7fd86-692c-4d50-ac65-3fcd4c193af4'
    labels = ()

    @classmethod
    def Overview(cls) -> str:
        return 'One page of Rule identifiers with an explicit Rule_Governs_Subject relation to a subject in a selected Graph.'
