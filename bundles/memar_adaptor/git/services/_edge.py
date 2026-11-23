#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from functools import wraps
from typing import Callable
from ..errors.errors import Error

def guarded(call: Callable) -> Callable:
    @wraps(call)
    def run(*arguments, **keywords):
        try:
            return call(*arguments, **keywords)
        except Error as failure:
            raise SystemExit(f'error: {failure}') from None
    return run
