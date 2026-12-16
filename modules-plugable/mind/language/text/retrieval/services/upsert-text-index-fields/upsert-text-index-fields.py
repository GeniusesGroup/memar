#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

from modules.process.service.invocation import service_invocation
from modules.process.scheduler.primitive.weight import Weight_Normal

class Text_Index_Upsert_Fields:

    def GetWeight(self):
        return Weight_Normal

    @service_invocation
    def Invoke(self, scope, holder, id, fields, values) -> None:
        # Memory store realizes Label_Postings.Replace as `.replace` and
        # Field_Values.Replace as `.replace_fields` on one object.
        writer = getattr(values, 'replace_fields', None) or values.replace
        writer(scope, holder, id, fields)
