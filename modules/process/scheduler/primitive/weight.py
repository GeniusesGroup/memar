# For license and copyright information please see the LEGAL file in the code repository
from enum import IntEnum


class Weight(IntEnum):
    Unset = 0
    Lowest = 1
    Lower = 2
    Low = 3
    Normal = 4
    TimeSensitive = 255


Weight_Unset = Weight.Unset
Weight_Lowest = Weight.Lowest
Weight_Lower = Weight.Lower
Weight_Low = Weight.Low
Weight_Normal = Weight.Normal
Weight_TimeSensitive = Weight.TimeSensitive


def checked_weight(value):
    """Validate a declared service weight. Unset does not declare importance."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Service weight must be an integer Weight")
    if not 1 <= value <= 255:
        raise ValueError("Service weight must be between 1 and 255")
    return value
