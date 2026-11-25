#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import struct
from typing import Any, Sequence
from modules.identity.identifier.spelling import parse as parse_identifier_text, text as identifier_text
_U16 = struct.Struct('>H')
_U64 = struct.Struct('>Q')
TAG_LAYOUT = 0
TAG_COMPACT = 1
TAG_PER_EDGE = 2
TAG_IN_COMPACT = 3
TAG_IN_PER_EDGE = 4
GRAPH_TAGS = frozenset({TAG_LAYOUT, TAG_COMPACT, TAG_PER_EDGE, TAG_IN_COMPACT, TAG_IN_PER_EDGE})

def pack(parts: Sequence[bytes]) -> bytes:
    out = bytearray()
    for each in parts:
        out += _U16.pack(len(each))
        out += each
    return bytes(out)

def take(buf: bytes, at: int) -> tuple[bytes, int]:
    length = _U16.unpack_from(buf, at)[0]
    at += 2
    return (buf[at:at + length], at + length)

def adj_key(tag: int, frm: bytes, relation: bytes) -> bytes:
    return bytes([tag]) + pack([frm, relation])

def layout_key(frm: bytes, relation: bytes) -> bytes:
    return adj_key(TAG_LAYOUT, frm, relation)

def per_edge_key(tag: int, frm: bytes, relation: bytes, slot: int) -> bytes:
    return adj_key(tag, frm, relation) + _U64.pack(slot)

def parse_adj(address: bytes) -> tuple[int, bytes, bytes] | None:
    if not isinstance(address, bytes) or len(address) < 2 or address[0] not in GRAPH_TAGS:
        return None
    if address[0] in (TAG_PER_EDGE, TAG_IN_PER_EDGE) and len(address) >= 10:
        try:
            frm, at = take(address, 1)
            relation, at = take(address, at)
            if at + 8 == len(address):
                return (address[0], frm, relation)
        except (struct.error, IndexError):
            return None
        return None
    try:
        frm, at = take(address, 1)
        relation, at = take(address, at)
        if at != len(address):
            return None
        return (address[0], frm, relation)
    except (struct.error, IndexError):
        return None

def parse_side_ref(ref: bytes) -> tuple[int, bytes, bytes, int] | None:
    if not ref or ref[0] not in (TAG_COMPACT, TAG_PER_EDGE, TAG_IN_COMPACT, TAG_IN_PER_EDGE):
        return None
    try:
        frm, at = take(ref, 1)
        relation, at = take(ref, at)
        if at + 8 != len(ref):
            return None
        slot = _U64.unpack_from(ref, at)[0]
        return (ref[0], frm, relation, slot)
    except (struct.error, IndexError):
        return None

_GRAPH_ADDRESS_MAGIC = b'GA\x01'


def graph_identifier_bytes(identifier: Any) -> bytes:
    if type(identifier) is bytes:
        return identifier if len(identifier) == 16 else b''
    read_value = getattr(identifier, 'read_value', None)
    if callable(read_value):
        value = read_value()
        if type(value) is int and 0 <= value < 1 << 128:
            return value.to_bytes(16, 'big')
    return b''


def graph_address_prefix(identifier: Any) -> bytes:
    value = graph_identifier_bytes(identifier)
    if len(value) != 16:
        raise ValueError('Graph_Identifier must contain exactly 16 bytes')
    return _GRAPH_ADDRESS_MAGIC + value


def graph_address(identifier: Any, local_address: bytes) -> bytes:
    if type(local_address) is not bytes:
        raise TypeError('graph-local address must be bytes')
    return graph_address_prefix(identifier) + local_address


def graph_address_parts(address: bytes) -> tuple[bytes, bytes] | None:
    prefix_length = len(_GRAPH_ADDRESS_MAGIC) + 16
    if type(address) is not bytes or len(address) < prefix_length or not address.startswith(_GRAPH_ADDRESS_MAGIC):
        return None
    return (address[len(_GRAPH_ADDRESS_MAGIC):prefix_length], address[prefix_length:])


def graph_address_string(address: bytes) -> str:
    parts = graph_address_parts(address)
    if parts is None:
        raise ValueError('invalid Graph_Address bytes')
    identifier, local_address = parts
    return f'graph-address:{identifier_text(identifier)}/{local_address.hex()}'


def graph_address_from_string(value: str) -> bytes:
    if type(value) is not str or not value.startswith('graph-address:'):
        raise ValueError('invalid Graph_Address string')
    body = value[len('graph-address:'):]
    if body.count('/') != 1:
        raise ValueError('invalid Graph_Address string')
    identifier, local_hex = body.split('/', 1)
    if len(local_hex) % 2 or any(character not in '0123456789abcdef' for character in local_hex):
        raise ValueError('invalid Graph_Address local key')
    encoded = graph_address(parse_identifier_text(identifier), bytes.fromhex(local_hex))
    if graph_address_string(encoded) != value:
        raise ValueError('Graph_Address string is not canonical')
    return encoded
