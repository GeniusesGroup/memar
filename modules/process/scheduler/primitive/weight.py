# For license and copyright information please see the LEGAL file in the code repository
"""Scheduling weight. A queued execution captures the numeric value at submission."""


class Weight:
    def __init__(self, value=None):
        if value is not None and isinstance(value, bool):
            raise TypeError("A weight must be an integer or Weight")
        self._value = 0
        self._is_set = False
        if value is not None:
            self._value = checked_weight(value)
            self._is_set = True

    def SetHighest(self):
        self._value = 255
        self._is_set = True

    def SetLowest(self):
        self._value = 0
        self._is_set = True

    def Set(self, value):
        try:
            self._value = checked_weight(value)
            self._is_set = True
            return None
        except (TypeError, ValueError) as error:
            return error

    def IsHigher(self, other):
        return checked_weight(self) > checked_weight(other)


def checked_weight(value):
    """Return a stable numeric snapshot. A fresh Weight without a set value is invalid."""
    if isinstance(value, Weight):
        if not value._is_set:
            raise ValueError("Weight has not been set")
        value = value._value
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Service weight must be an integer Weight")
    if not 0 <= value <= 255:
        raise ValueError("Service weight must be between 0 and 255")
    return int(value)


# Existing service policies use these numeric presets.
Weight_Unset = -1
Weight_Lowest = 0
Weight_Lower = 2
Weight_Low = 3
Weight_Normal = 4
Weight_TimeSensitive = 255
