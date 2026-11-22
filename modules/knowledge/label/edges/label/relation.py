#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import uuid
from modules.knowledge.label.labels.Label import Label_Label
from modules.knowledge.label.labels.label_of import Label_Label_Of
from modules.knowledge.label.primitive.label import Label

LABEL = uuid.UUID(Label_Label.id).bytes
LABEL_OF = uuid.UUID(Label_Label_Of.id).bytes


def id_bytes(label: Label) -> bytes:
    return uuid.UUID(label.id).bytes
