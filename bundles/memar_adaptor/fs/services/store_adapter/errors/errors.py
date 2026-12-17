#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations

class Error_Filesystem_Memory_BadParameter(Exception):
    def summary(self) -> str:
        return 'A filesystem memory parameter is invalid'

class Error_Filesystem_Memory_BadAddress(Exception):
    def summary(self) -> str:
        return 'An address cannot be mapped to a filesystem resource'

class Error_Filesystem_Memory_RootCollision(Exception):
    def summary(self) -> str:
        return 'One memory root contains another memory root'

class Error_Filesystem_Memory_BadBody(Exception):
    def summary(self) -> str:
        return 'A node file contains an invalid part'

class Error_Filesystem_Memory_BadPartsFormat(Error_Filesystem_Memory_BadParameter):
    def summary(self) -> str:
        return 'The memory parts format is not registered'

BadParameter = Error_Filesystem_Memory_BadParameter
BadAddress = Error_Filesystem_Memory_BadAddress
RootCollision = Error_Filesystem_Memory_RootCollision
BadBody = Error_Filesystem_Memory_BadBody
BadPartsFormat = Error_Filesystem_Memory_BadPartsFormat
