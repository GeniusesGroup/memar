# For license and copyright information please see the LEGAL file in the code repository

import hashlib
import re
import uuid
from datetime import datetime, timezone

from .errors.invalid_value import Identifier_Error_InvalidValue
from .identifier import complete_bytes
from .spelling import parse, text

_MILLISECOND = 1000000
_NANOSECOND = 1000000000
_UUID7 = 7
_COORDINATE_MAX = (1 << 64) - 1
_CURRENT_IDENTIFIER_MIN = 1577836800 * _NANOSECOND
_TASK_SEED = b"memar://modules/identity/thing/id|"
_TASK_CURRENT = re.compile(r"^(\d{8})-T(\d{6})Z-(\d+)(?:-(\d+))?$", re.ASCII)
_TASK_COMPACT = re.compile(r"^(\d{8})T(\d{6})Z-(\d+)-(\d+)$", re.ASCII)
_TASK_NANOS = re.compile(r"^(\d+)-([0-9a-fA-F]{16})(?:-(\d+))?$", re.ASCII)
_TASK_NANO_MIN = 1577836800 * 1000000000
_TASK_NANO_MAX = 4102444800 * 1000000000


def adopt_earlier(value):
    """Read a UUIDv7 as a Memar identifier.

    The millisecond clock is kept, and the 12-bit rand_a becomes the
    nanoseconds inside that millisecond. The last 8 bytes are kept.
    A value with no UUIDv7 clock is refused: it needs adopt_issued.
    """
    raw = complete_bytes(value)
    if raw[6] >> 4 != _UUID7:
        raise Identifier_Error_InvalidValue()
    milliseconds = int.from_bytes(raw[:6], "big")
    rand_a = int.from_bytes(raw[6:8], "big") & 0x0FFF
    coordinate = milliseconds * _MILLISECOND + rand_a
    return _pack(coordinate, raw[8:])


def adopt_legacy_uuid7(value):
    """Return a current Identifier, adopting a legacy UUIDv7 when present.

    Current Memar identifiers use the first eight bytes as nanoseconds since
    the epoch. A legacy UUIDv7 with its same version and variant bits has a
    first-eight-byte value below the current Identifier epoch floor, so those
    old values can be recognized without treating current identifiers that
    happen to carry UUIDv7 bits as legacy.
    """
    raw = complete_bytes(value)
    if raw[6] >> 4 != _UUID7 or raw[8] & 0xC0 != 0x80:
        return raw
    if int.from_bytes(raw[:8], "big") >= _CURRENT_IDENTIFIER_MIN:
        return raw
    return adopt_earlier(raw)


def adopt_issued(value, issued_at):
    """Place an earlier 16-byte identity on a real issuance time.

    issued_at is the file's write time or the git commit that introduced
    the name, so different files do not share one day. A UUIDv7 keeps its
    own clock. Any other value takes issued_at's second, with a nanosecond
    offset from the old bytes so names written together stay distinct.
    The last 8 bytes are kept. Older spellings are not guessed here.
    """
    raw = complete_bytes(value)
    if raw[6] >> 4 == _UUID7:
        return adopt_earlier(raw)
    if not isinstance(issued_at, datetime) or issued_at.tzinfo is None:
        raise Identifier_Error_InvalidValue()
    second = int(issued_at.timestamp())
    if second < 0:
        raise Identifier_Error_InvalidValue()
    fraction = int.from_bytes(raw[:4], "big") % _NANOSECOND
    return _pack(second * _NANOSECOND + fraction, raw[8:])


def earlier_name(name, namespace=None):
    """The 16 bytes a name had before adopt_name. Kept so a stored edge can be found."""
    if type(name) is not str:
        raise Identifier_Error_InvalidValue()
    space = uuid.NAMESPACE_URL if namespace is None else namespace
    return uuid.uuid5(space, name).bytes


def adopt_name(name, issued_at, namespace=None):
    """The Memar identifier for the UUID5 of name, issued at issued_at."""
    return adopt_issued(earlier_name(name, namespace), issued_at)


def service_id(former, issued_at):
    """The Memar identifier text for a service id that was issued earlier."""
    if type(former) is not str:
        raise Identifier_Error_InvalidValue()
    return text(adopt_issued(parse(former), issued_at))


def _task_moment(date, clock):
    try:
        return datetime.strptime(date + clock, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _former_task_clock(task_id):
    """Sixteen bytes the civil task-folder id used to mint before adopt_earlier."""
    found = _TASK_CURRENT.match(task_id) or _TASK_COMPACT.match(task_id)
    if found is None:
        raise Identifier_Error_InvalidValue()
    moment = _task_moment(found[1], found[2])
    if moment is None:
        raise Identifier_Error_InvalidValue()
    stamp = int(moment.timestamp()) * 1000
    random_bits = int.from_bytes(hashlib.sha256(_TASK_SEED + task_id.encode("utf-8")).digest()[:10], "big")
    number = (
        stamp << 80
        | _UUID7 << 76
        | (random_bits >> 68 & 4095) << 64
        | 2 << 62
        | random_bits & (1 << 62) - 1
    )
    return number.to_bytes(16, "big")


def adopt_task_id(task_id):
    """Memar identifier for a task folder id that was used as a graph key before Generate."""
    if type(task_id) is not str:
        raise Identifier_Error_InvalidValue()
    found = _TASK_CURRENT.match(task_id) or _TASK_COMPACT.match(task_id)
    if found is not None:
        return adopt_earlier(_former_task_clock(task_id))
    nanos = _TASK_NANOS.match(task_id)
    if nanos is not None:
        coordinate = int(nanos[2], 16)
        if _TASK_NANO_MIN <= coordinate <= _TASK_NANO_MAX:
            tail = hashlib.sha256(_TASK_SEED + task_id.encode("utf-8")).digest()[:8]
            return coordinate.to_bytes(8, "big") + tail
    raise Identifier_Error_InvalidValue()


def _pack(coordinate, tail):
    if type(coordinate) is not int or not 0 <= coordinate <= _COORDINATE_MAX:
        raise Identifier_Error_InvalidValue()
    if type(tail) is not bytes or len(tail) != 8:
        raise Identifier_Error_InvalidValue()
    return coordinate.to_bytes(8, "big") + tail
