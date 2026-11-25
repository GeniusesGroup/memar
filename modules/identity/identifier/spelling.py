# For license and copyright information please see the LEGAL file in the code repository

import re
from secrets import token_bytes
from time import time_ns

from .errors.invalid_value import Identifier_Error_InvalidValue
from .errors.value import Identifier_Error_InvalidBytes
from .identifier import complete_bytes

_DASHED = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
_BARE = re.compile(r"^[0-9a-f]{32}$")
_COORDINATE_MAX = (1 << 64) - 1
_SPECIMEN_COORDINATE = 1767225600 * 1000000000


def text(value):
    """The 8-4-4-4-12 spelling of 16 identifier bytes. Stored keys still use this spelling."""
    digits = complete_bytes(value).hex()
    return f"{digits[0:8]}-{digits[8:12]}-{digits[12:16]}-{digits[16:20]}-{digits[20:32]}"


def parse(value):
    """Read that spelling, a bare 32 hex digits, or the same text in braces or with a urn:uuid: prefix."""
    if type(value) is not str:
        raise Identifier_Error_InvalidValue()
    body = value.strip().lower()
    if body.startswith("urn:uuid:"):
        body = body[9:]
    if len(body) >= 2 and body[0] == "{" and body[-1] == "}":
        body = body[1:-1]
    if _DASHED.fullmatch(body):
        digits = body.replace("-", "")
    elif _BARE.fullmatch(body):
        digits = body
    else:
        raise Identifier_Error_InvalidValue()
    return complete_bytes(bytes.fromhex(digits))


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
