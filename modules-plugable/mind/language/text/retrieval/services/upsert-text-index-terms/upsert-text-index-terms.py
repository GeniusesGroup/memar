#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.service.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal


class Text_Index_Upsert_Terms:

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, scope, holder, id, terms, postings) -> None:
        postings.replace_terms(scope, holder, id, terms)
