#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository

from dataclasses import dataclass


@dataclass(frozen=True)
class Text_Link:
    locator: str

    def GetLocator(self) -> str:
        return self.locator
