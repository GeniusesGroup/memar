#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from __future__ import annotations
from importlib import import_module
from pathlib import Path
_header = import_module('modules.knowledge.text.services.header_text')
Storage_File = import_module('bundles.memar_adaptor.fs.services.storage').Storage_File

TASK_IDENTIFIER = '6e94ed31-f133-485c-a3c0-72def253b37b'
G2_IDENTIFIER = 'fec2d0e7-eb2b-4179-9f94-2b38b956849f'
FIRST_GENERATION_IDENTIFIER = '0594ae4f-8708-434f-9d42-d489f4089c09'
WRITER_FACT = 'writer'
CONVERTED_FROM_FACT = 'converted_from'
PREVIOUS_FOLDER = 'previous'
CONVERSION_SERVICE = 'modules-plugable/management/task/services/task_conversion.py'
FACTS_NAME = 'task.yaml'


def writer_of(folder: Path) -> tuple:
    path = folder / FACTS_NAME
    try:
        data = Storage_File(path, watch_root=folder).get_file_data()
    except OSError:
        return (FIRST_GENERATION_IDENTIFIER, False)
    stamp = _header.parse(data.decode('utf-8-sig').splitlines()).get(WRITER_FACT, '').strip()
    if not stamp:
        return (FIRST_GENERATION_IDENTIFIER, False)
    return (stamp, True)


def is_task_record(folder: Path) -> bool:
    return (folder / FACTS_NAME).is_file()


def count_written_by(root: Path, writer: str) -> int:
    return sum(1 for folder in sorted(root.iterdir()) if folder.is_dir() and is_task_record(folder) and writer_of(folder)[0] == writer)
