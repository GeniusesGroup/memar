#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import unicodedata
from typing import Any

KIND_NORMALIZED_TEXT = 'normalized_text'
KIND_TOKEN_IDS = 'token_ids'
EDGE_HAS_PREPARATION = 'has_preparation'


def source_hash(text: str) -> bytes:
    return hashlib.sha256(text.encode('utf-8')).digest()


def normalize_text(text: str) -> str:
    return unicodedata.normalize('NFC', text)


def tokenize(text: str) -> tuple[int, ...]:
    vocab: dict[str, int] = {}
    ids: list[int] = []
    for word in normalize_text(text).split():
        if word not in vocab:
            vocab[word] = len(vocab)
        ids.append(vocab[word])
    return tuple(ids)


@dataclass(frozen=True)
class PreparationArtifact:
    artifact_id: str
    content_id: str
    kind: str
    prepared_from_hash: bytes
    preparer_tag: str
    body: Any
    is_content: bool = False
    edge: str = EDGE_HAS_PREPARATION


class PreparationStore:

    def __init__(self) -> None:
        self._by_content: dict[str, list[PreparationArtifact]] = {}
        self._seq = 0

    def _next_id(self) -> str:
        self._seq += 1
        return f'prep:{self._seq}'

    def attach(self, artifact: PreparationArtifact) -> PreparationArtifact:
        if artifact.is_content:
            raise ValueError('preparation artifact must not be Content')
        held = self._by_content.setdefault(artifact.content_id, [])
        kept = [item for item in held if not (item.kind == artifact.kind and item.preparer_tag == artifact.preparer_tag)]
        kept.append(artifact)
        self._by_content[artifact.content_id] = kept
        return artifact

    def list_for(self, content_id: str) -> list[PreparationArtifact]:
        return list(self._by_content.get(content_id, ()))

    def get_valid(self, content_id: str, kind: str, source_text: str, preparer_tag: str) -> PreparationArtifact | None:
        expected = source_hash(source_text)
        for artifact in self._by_content.get(content_id, ()):
            if artifact.kind != kind or artifact.preparer_tag != preparer_tag:
                continue
            if artifact.prepared_from_hash == expected:
                return artifact
        return None

    def invalidate_mismatched(self, content_id: str, source_text: str) -> int:
        expected = source_hash(source_text)
        held = self._by_content.get(content_id, [])
        keep = [artifact for artifact in held if artifact.prepared_from_hash == expected]
        removed = len(held) - len(keep)
        self._by_content[content_id] = keep
        return removed


def prepare_normalized(store: PreparationStore, content_id: str, text: str, preparer_tag: str) -> PreparationArtifact:
    body = normalize_text(text)
    artifact = PreparationArtifact(
        artifact_id=store._next_id(),
        content_id=content_id,
        kind=KIND_NORMALIZED_TEXT,
        prepared_from_hash=source_hash(text),
        preparer_tag=preparer_tag,
        body=body,
    )
    return store.attach(artifact)


def prepare_tokens(store: PreparationStore, content_id: str, text: str, preparer_tag: str) -> PreparationArtifact:
    artifact = PreparationArtifact(
        artifact_id=store._next_id(),
        content_id=content_id,
        kind=KIND_TOKEN_IDS,
        prepared_from_hash=source_hash(text),
        preparer_tag=preparer_tag,
        body=tokenize(text),
    )
    return store.attach(artifact)
