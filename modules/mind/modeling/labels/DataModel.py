#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.declared_label import DeclaredLabel
from modules.mind.modeling.labels.Model import Label_Model


class Label_DataModel(DeclaredLabel):
    title = 'data model'
    id = '20261212-T122122.406800602Z-0B3D57EE8AC6DDD4'
    labels = (Label_Model,)

    @classmethod
    def Overview(cls) -> str:
        return """Classifies a Model whose primary purpose is to represent the concepts, data elements, relationships, and constraints used to describe a domain's data. It is a narrower representational classification under Model. The label does not mean a stored datum, a particular database schema, serialization format, programming-language data structure, or implementation artifact by itself; apply it only when the content actually presents a model of domain data."""
