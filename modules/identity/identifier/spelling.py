# For license and copyright information please see the LEGAL file in the code repository

from secrets import token_bytes
from time import time_ns
import re

from .errors.invalid_value import Identifier_Error_InvalidValue
from .errors.value import Identifier_Error_InvalidBytes
from .identifier import complete_bytes
from .errors.not_decodable import Identifier_Error_NotDecodable
from .readable import decode_readable, encode_readable
_COORDINATE_MAX = (1 << 64) - 1
_SPECIMEN_COORDINATE = 1767225600 * 1000000000
_STORED_FORMER = re.compile(r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}")


def text(value):
    """The canonical coordinate-and-discriminator spelling of an Identifier."""
    return encode_readable(complete_bytes(value))


def parse(value):
    """Read the canonical coordinate-and-discriminator spelling of an Identifier."""
    if type(value) is not str:
        raise Identifier_Error_InvalidValue()
    try:
        return complete_bytes(decode_readable(value))
    except Identifier_Error_NotDecodable:
        raise Identifier_Error_InvalidValue()


def read_stored(value):
    """Read the canonical spelling or the former 16-byte stored spelling.

    This reader exists for immutable timeline records. It preserves their
    identifier bytes exactly; new text is always written with ``text``.
    """
    try:
        return parse(value)
    except Identifier_Error_InvalidValue:
        if type(value) is str and _STORED_FORMER.fullmatch(value):
            return bytes.fromhex(value.replace('-', ''))
        raise


def is_text(value):
    try:
        parse(value)
    except (Identifier_Error_InvalidValue, Identifier_Error_InvalidBytes):
        return False
    return True


def fresh():
    """A new identifier. The high 64 bits are the issuance nanoseconds; the low 64 bits are entropy."""
    coordinate = time_ns()
    if type(coordinate) is not int or not 0 <= coordinate <= _COORDINATE_MAX:
        raise Identifier_Error_InvalidValue()
    return coordinate.to_bytes(8, "big") + token_bytes(8)


def specimen(number):
    """A stable identifier for tests. `number` is the low 64 bits. The issuance second is 2026-01-01T00:00:00Z."""
    if type(number) is not int or not 0 <= number <= _COORDINATE_MAX:
        raise Identifier_Error_InvalidValue()
    return _SPECIMEN_COORDINATE.to_bytes(8, "big") + number.to_bytes(8, "big")
