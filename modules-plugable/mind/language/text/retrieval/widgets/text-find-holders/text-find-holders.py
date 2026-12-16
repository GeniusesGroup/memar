#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class Text_Find_Holders:

    def find(self, scope, text, preds, index, score, excluded, limit):
        return score.Invoke(scope, text, preds, index, excluded, limit)
