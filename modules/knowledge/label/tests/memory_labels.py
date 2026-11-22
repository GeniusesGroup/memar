#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from modules.knowledge.label.primitive.label import Labels
ATTEMPTS = 5

class Changed(Exception):
    pass

class Memory:

    def __init__(self, **held: Labels) -> None:
        self.held = dict(held)
        self.versions = {thing: 0 for thing in held}
        self.interfere = {}
        self.puts = 0
        self.makes = 0

    def get(self, thing: str) -> Labels:
        return self.held.get(thing, Labels())

    def put(self, thing: str, labels: Labels) -> None:
        self.puts += 1
        self.held[thing] = labels
        self.versions[thing] = self.versions.get(thing, 0) + 1

    def edit(self, thing: str, make) -> None:
        for _ in range(ATTEMPTS):
            version = self.versions.get(thing, 0)
            wanted = make(self.get(thing))
            self.makes += 1
            if wanted is None:
                return
            if thing in self.interfere:
                self.held[thing] = self.interfere.pop(thing)
                self.versions[thing] = version + 1
            if self.versions.get(thing, 0) != version:
                continue
            self.put(thing, wanted)
            return
        raise Changed(thing)
