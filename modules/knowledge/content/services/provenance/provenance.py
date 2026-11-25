#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
from dataclasses import dataclass

ADAPTORS = frozenset({'cursor', 'cli', 'codex', 'claude-code', 'mcp', 'memar_adaptor'})
MODEL_USER_PREFIX = 'model:'


class AdaptorAsUser(ValueError):
    pass


@dataclass(frozen=True)
class ProvenanceAttachment:
    user_id: str
    model_version: str
    bag_content_ids: tuple[str, ...]
    adaptor: str


def _as_adaptor(name: str) -> str:
    return name.strip().lower()


def model_user(family: str, model_version: str | None=None) -> str:
    del model_version
    word = family.strip()
    if not word:
        raise ValueError('family')
    if _as_adaptor(word) in ADAPTORS:
        raise AdaptorAsUser(f'adaptor {word!r} is not a User')
    return f'{MODEL_USER_PREFIX}{word.lower()}'


def for_model_produced(
    *,
    family: str,
    model_version: str,
    bag_content_ids: tuple[str, ...],
    adaptor: str,
) -> ProvenanceAttachment:
    user_id = model_user(family, model_version)
    tag = _as_adaptor(adaptor)
    if not tag:
        raise ValueError('adaptor')
    if tag not in ADAPTORS:
        tag = adaptor.strip()
    return ProvenanceAttachment(
        user_id=user_id,
        model_version=model_version,
        bag_content_ids=tuple(bag_content_ids),
        adaptor=tag,
    )


def header_fields(attachment: ProvenanceAttachment) -> dict[str, str]:
    return {
        'author': attachment.user_id,
        'model_version': attachment.model_version,
        'bag_content_ids': ','.join(attachment.bag_content_ids),
        'adaptor': attachment.adaptor,
    }
