#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
"""Compile-once, cache-many runtime for Additive Knowledge Capability_Packs.

Realizes the three Mind Learning services:
- Compile_Capability_Pack      (`learning_compile_capability_pack`)
- Resolve_Compiled_Capability  (`learning_resolve_compiled_capability`)
- Invalidate_Compiled_Capability (`learning_invalidate_compiled_capability`)

A Capability_Pack bundles the explicit Practice/specification Contents, governing Rules,
optional formal validator Service, and target command Timeline that codify or target a
Language_Identifier or Skill_Identifier (under Memar's Content -> Practice -> Skill
distinction). The resulting Compiled_Capability_Artifact is a non-Content preparation
artifact pinned to a Normative_Mark so hot execution paths never recompile prose.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from importlib import import_module
import json
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class CapabilityPackSpec:
    pack_id: str
    kind: str  # 'language' or 'skill'
    target_identifier: str
    content_paths: tuple[str, ...]
    rule_paths: tuple[str, ...] = ()
    validator_service: str = ''
    command_timeline: str = ''


@dataclass(frozen=True)
class CompiledCapabilityArtifact:
    artifact_id: str
    pack_id: str
    kind: str
    target_identifier: str
    substrate: str
    normative_mark: str
    content_paths: tuple[str, ...]
    rule_paths: tuple[str, ...]
    validator_service: str
    command_timeline: str
    compiled_index: dict


def default_cache_path(root: Path) -> Path:
    return Path(root) / 'temp' / 'learning_capability_cache.json'


def _norm_rel(rel: str) -> str:
    return rel.lstrip('/')


def compute_normative_mark(root: Path, spec: CapabilityPackSpec) -> str:
    """Compute deterministic Normative_Mark SHA-256 over pack metadata and live source bytes."""
    root = Path(root)
    h = hashlib.sha256()
    for field in (spec.pack_id, spec.kind, spec.target_identifier, spec.validator_service, spec.command_timeline):
        h.update(field.encode('utf-8'))
        h.update(b'\0')
    for rel in sorted({_norm_rel(p) for p in spec.content_paths} | {_norm_rel(p) for p in spec.rule_paths}):
        h.update(rel.encode('utf-8'))
        h.update(b'\0')
        p = root / rel
        if p.is_file():
            h.update(p.read_bytes())
        else:
            h.update(b'<missing>')
        h.update(b'\0')
    return h.hexdigest()


def _load_store(cache_path: Path) -> dict[str, dict]:
    if not cache_path.is_file():
        return {}
    try:
        raw = json.loads(cache_path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return {}
    return raw if isinstance(raw, dict) else {}


def _save_store(cache_path: Path, data: dict[str, dict]) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def _cache_key(pack_id: str, substrate: str) -> str:
    return json.dumps([pack_id, substrate], separators=(',', ':'))


def _artifact_from_dict(d: dict) -> CompiledCapabilityArtifact:
    return CompiledCapabilityArtifact(
        artifact_id=str(d['artifact_id']),
        pack_id=str(d['pack_id']),
        kind=str(d['kind']),
        target_identifier=str(d['target_identifier']),
        substrate=str(d['substrate']),
        normative_mark=str(d['normative_mark']),
        content_paths=tuple(d.get('content_paths', ())),
        rule_paths=tuple(d.get('rule_paths', ())),
        validator_service=str(d.get('validator_service', '')),
        command_timeline=str(d.get('command_timeline', '')),
        compiled_index=dict(d.get('compiled_index', {})),
    )


def _artifact_to_dict(a: CompiledCapabilityArtifact) -> dict:
    return {
        'artifact_id': a.artifact_id,
        'pack_id': a.pack_id,
        'kind': a.kind,
        'target_identifier': a.target_identifier,
        'substrate': a.substrate,
        'normative_mark': a.normative_mark,
        'content_paths': list(a.content_paths),
        'rule_paths': list(a.rule_paths),
        'validator_service': a.validator_service,
        'command_timeline': a.command_timeline,
        'compiled_index': a.compiled_index,
    }


def _extract_compiled_index(root: Path, spec: CapabilityPackSpec) -> dict:
    """Build substrate-prepared structural summary once during compilation (not on hot lookup)."""
    headings: dict[str, list[str]] = {}
    total_bytes = 0
    for rel in sorted({_norm_rel(p) for p in spec.content_paths} | {_norm_rel(p) for p in spec.rule_paths}):
        p = Path(root) / rel
        if not p.is_file():
            headings[rel] = []
            continue
        raw = p.read_bytes()
        total_bytes += len(raw)
        text = raw.decode('utf-8', errors='replace')
        headings[rel] = [
            line.lstrip('#').strip()
            for line in text.splitlines()
            if line.startswith('#')
        ][:32]
    return {
        'source_count': len(headings),
        'source_bytes': total_bytes,
        'headings': headings,
    }


def compile_capability_pack(
    root: Path,
    spec: CapabilityPackSpec,
    *,
    substrate: str = 'default',
    cache_path: Path | None = None,
) -> tuple[CompiledCapabilityArtifact, bool]:
    """Compile a Capability_Pack once for SUBSTRATE and cache it; returns (artifact, cache_hit)."""
    if not spec.pack_id.strip():
        raise ValueError('pack_id must be non-empty')
    if spec.kind not in ('language', 'skill'):
        raise ValueError(f"kind must be 'language' or 'skill', got {spec.kind!r}")
    if not spec.target_identifier.strip():
        raise ValueError('target_identifier must be non-empty')
    if not substrate.strip():
        raise ValueError('substrate must be non-empty')

    cpath = cache_path if cache_path is not None else default_cache_path(root)
    mark = compute_normative_mark(root, spec)
    store = _load_store(cpath)
    key = _cache_key(spec.pack_id, substrate)
    existing = store.get(key)
    if existing is not None and existing.get('normative_mark') == mark:
        return (_artifact_from_dict(existing), True)

    artifact_id = f'compiled:{spec.pack_id}:{substrate}:{mark[:12]}'
    artifact = CompiledCapabilityArtifact(
        artifact_id=artifact_id,
        pack_id=spec.pack_id,
        kind=spec.kind,
        target_identifier=spec.target_identifier,
        substrate=substrate,
        normative_mark=mark,
        content_paths=tuple(_norm_rel(p) for p in spec.content_paths),
        rule_paths=tuple(_norm_rel(p) for p in spec.rule_paths),
        validator_service=spec.validator_service,
        command_timeline=spec.command_timeline,
        compiled_index=_extract_compiled_index(root, spec),
    )
    store[key] = _artifact_to_dict(artifact)
    _save_store(cpath, store)
    return (artifact, False)


def resolve_compiled_capability(
    root: Path,
    pack_id: str,
    *,
    substrate: str = 'default',
    expected_normative_mark: str | None = None,
    verify_live_sources: bool = True,
    cache_path: Path | None = None,
) -> CompiledCapabilityArtifact | None:
    """Resolve a cached Compiled_Capability_Artifact without recompiling prose.

    Returns None when uncached or stale (source Normative_Mark drifted).
    """
    cpath = cache_path if cache_path is not None else default_cache_path(root)
    store = _load_store(cpath)
    entry = store.get(_cache_key(pack_id, substrate))
    if entry is None:
        return None
    artifact = _artifact_from_dict(entry)
    if expected_normative_mark is not None and artifact.normative_mark != expected_normative_mark:
        return None
    if verify_live_sources:
        spec = CapabilityPackSpec(
            pack_id=artifact.pack_id,
            kind=artifact.kind,
            target_identifier=artifact.target_identifier,
            content_paths=artifact.content_paths,
            rule_paths=artifact.rule_paths,
            validator_service=artifact.validator_service,
            command_timeline=artifact.command_timeline,
        )
        if compute_normative_mark(root, spec) != artifact.normative_mark:
            return None
    return artifact


def invalidate_compiled_capability(
    root: Path,
    pack_id: str,
    *,
    substrate: str | None = None,
    cache_path: Path | None = None,
) -> int:
    """Invalidate cached Compiled_Capability_Artifact entries for PACK_ID (one substrate or all)."""
    cpath = cache_path if cache_path is not None else default_cache_path(root)
    store = _load_store(cpath)
    if substrate is not None:
        targets = [_cache_key(pack_id, substrate)]
    else:
        targets = [k for k, v in store.items() if isinstance(v, dict) and v.get('pack_id') == pack_id]
    removed = 0
    for key in targets:
        if key in store:
            del store[key]
            removed += 1
    if removed:
        _save_store(cpath, store)
    return removed


def _cli_compile_capability_pack(
    *,
    pack_id: str,
    kind: str,
    target_identifier: str,
    content: tuple[str, ...] | None = None,
    rule: tuple[str, ...] | None = None,
    validator_service: str = '',
    command_timeline: str = '',
    substrate: str = 'default',
) -> str:
    _ref = import_module('modules.knowledge.content.services.reference')
    root = _ref.content_root()
    spec = CapabilityPackSpec(
        pack_id=pack_id,
        kind=kind,
        target_identifier=target_identifier,
        content_paths=tuple(_norm_rel(c) for c in (content or ())),
        rule_paths=tuple(_norm_rel(r) for r in (rule or ())),
        validator_service=validator_service,
        command_timeline=command_timeline,
    )
    artifact, hit = compile_capability_pack(root, spec, substrate=substrate)
    status = 'cache-hit' if hit else 'compiled'
    return (
        f'{status} | artifact={artifact.artifact_id} | pack={artifact.pack_id} | '
        f'kind={artifact.kind} | target={artifact.target_identifier} | mark={artifact.normative_mark[:16]}'
    )


def _cli_resolve_compiled_capability(
    *,
    pack_id: str,
    substrate: str = 'default',
    normative_mark: str | None = None,
) -> str:
    _ref = import_module('modules.knowledge.content.services.reference')
    root = _ref.content_root()
    artifact = resolve_compiled_capability(
        root,
        pack_id,
        substrate=substrate,
        expected_normative_mark=normative_mark,
    )
    if artifact is None:
        return f'miss-or-stale | pack={pack_id} | substrate={substrate}'
    return (
        f'hit | artifact={artifact.artifact_id} | pack={artifact.pack_id} | '
        f'kind={artifact.kind} | target={artifact.target_identifier} | '
        f'sources={artifact.compiled_index.get("source_count", 0)} | mark={artifact.normative_mark[:16]}'
    )


def _cli_invalidate_compiled_capability(
    *,
    pack_id: str,
    substrate: str | None = None,
) -> str:
    _ref = import_module('modules.knowledge.content.services.reference')
    root = _ref.content_root()
    removed = invalidate_compiled_capability(root, pack_id, substrate=substrate)
    return f'invalidated={removed} | pack={pack_id}' + (f' | substrate={substrate}' if substrate else '')


declare = import_module('modules.process.service.primitive.declaration').declare
DECLARATIONS = (
    declare(
        _cli_compile_capability_pack,
        name='compile-capability-pack',
        summary='compile a Language or operational Skill Capability_Pack once into a version-pinned cache artifact',
        description='Compile a Capability_Pack (explicit Practice/specification Contents, governing Rules, optional validator Service, and target command Timeline) once for a target execution substrate and store it as a Normative_Mark-pinned non-Content preparation artifact. Reuses the cached artifact when the Normative_Mark is unchanged.',
        help={
            'pack_id': 'stable identifier for the Capability_Pack',
            'kind': 'capability kind: language or skill',
            'target_identifier': 'Language_Identifier or Skill_Identifier targeted by this pack',
            'content': 'relative path to a specification or Practice Content file (repeatable)',
            'rule': 'relative path to a governing Rule file (repeatable)',
            'validator_service': 'optional formal validator Service identifier',
            'command_timeline': 'optional target Timeline identifier for emitted operational commands',
            'substrate': 'target execution substrate name (default: default)',
        },
    ),
    declare(
        _cli_resolve_compiled_capability,
        name='resolve-compiled-capability',
        summary='resolve a cached Compiled_Capability_Artifact without recompiling human prose',
        description='Look up a compiled Capability_Pack artifact from the preparation cache and verify its Normative_Mark against live sources. Returns miss-or-stale when not yet compiled or when any underlying source changed.',
        help={
            'pack_id': 'Capability_Pack identifier to resolve',
            'substrate': 'target execution substrate name (default: default)',
            'normative_mark': 'optional exact Normative_Mark hash required',
        },
    ),
    declare(
        _cli_invalidate_compiled_capability,
        name='invalidate-compiled-capability',
        summary='invalidate cached Compiled_Capability_Artifact entries when source rules or specs change',
        description='Evict cached Compiled_Capability_Artifact preparation entries for a Capability_Pack (for one substrate or across all substrates).',
        help={
            'pack_id': 'Capability_Pack identifier to invalidate',
            'substrate': 'optional single substrate to evict; omit to evict all substrates for this pack',
        },
    ),
)
