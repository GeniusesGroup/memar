#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

"""modules-plugable/management/task/services/temp.py — where agent scratch goes, said in one sentence.

See [Agent scratch belongs to the agent app](/bundles/memar_adaptor/fs/rules/agent-scratch-belongs-to-the-agent-app/agent-scratch-belongs-to-the-agent-app.md).
An agent is told once, in the sentence below, where a task is opened (`ensure`),
claimed (`claim`, `claims`) and started (`start`); the sentence is kept here,
apart from `task_layout`, because the claim service names the claim file that
`task_layout` lists at a folder's top, and so cannot import it.
"""
from __future__ import annotations
from importlib import import_module
_m_memar_location = import_module('bundles.memar.services.location.memar_location')
TEMP_FOLDER = _m_memar_location.TEMP_FOLDER
TEMP_SENTENCE = "If you need temporary files, use your own agent app's scratch path outside Memar (Memar is separating from the filesystem), and prefer adding a tested service to Memar over writing throwaway scripts."
'The one sentence that tells an agent where temporary files go.'
