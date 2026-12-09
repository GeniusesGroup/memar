#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""modules-plugable/management/task/services/temp.py — where a task's temporary files go, said in one sentence.

A task's durable tree lives on the records branch; a draft that is later posted
as content, or a script's output that carries no content, is neither a content
nor a record. Scratch goes in the project's `temp/` root (`TEMP_FOLDER`, named
once in `bundles/memar/services/location/memar_location.py` as `scratch_root`),
never under `.agents/` (and never as `.agents/tmp_*`). A text that becomes a
content is posted with the verb's text / standard input, not staged as a file
first ([temp-holds-no-content](/modules-plugable/knowledge/documentation/documentation/rules/temp-holds-no-content/temp-holds-no-content.md)).
An agent is told once, in the sentence below, where a task is opened (`ensure`),
claimed (`claim`, `claims`) and started (`start`); the sentence is kept here,
apart from `task_layout`, because the claim service names the claim file that
`task_layout` lists at a folder's top, and so cannot import it.
"""
from __future__ import annotations
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
TEMP_FOLDER = _m_memar_location.TEMP_FOLDER
TEMP_SENTENCE = f"Temporary files that are not a task content — a script's output without content value — go in the project's {TEMP_FOLDER}/ scratch root (never under the agents folder or as agents/tmp_*), which is never archived."
'The one sentence that tells an agent where temporary files go.'
