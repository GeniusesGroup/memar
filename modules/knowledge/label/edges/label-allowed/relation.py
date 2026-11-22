#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import uuid

_BASE = 'memar://modules/knowledge/label/relation/'
LABEL_ALLOWED_IN = uuid.uuid5(uuid.NAMESPACE_URL, _BASE + 'label_allowed_in').bytes
ALLOWED_LABEL_IS = uuid.uuid5(uuid.NAMESPACE_URL, _BASE + 'allowed_label_is').bytes
