#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations


class Python_Service_Generator_Error(Exception):
    code = 'PythonServiceGeneratorError'

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class Error_Python_Service_InvalidSource(Python_Service_Generator_Error):
    code = 'InvalidSource'


class Error_Python_Service_InvalidTarget(Python_Service_Generator_Error):
    code = 'InvalidTarget'


class Error_Python_Service_InvalidMethodDeclaration(Python_Service_Generator_Error):
    code = 'InvalidMethodDeclaration'
