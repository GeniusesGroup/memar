# For license and copyright information please see the LEGAL file in the code repository
"""Scheduling weight. A queued execution captures the numeric value at submission."""


class Weight:
    def __init__(self, value=0):
        if isinstance(value, bool) or not isinstance(value, (int, Weight)):
            raise TypeError("A weight must be an integer or Weight")
        self._value = 0
        if value != 0:
            error = self.Set(value)
            if error is not None:
                raise error

    def SetHighest(self):
        self._value = 255

    def SetLowest(self):
        self._value = 1

    def Set(self, value):
        try:
            self._value = checked_weight(value)
            return None
        except (TypeError, ValueError) as error:
            return error

    def IsHigher(self, other):
        return checked_weight(self) > checked_weight(other)


def checked_weight(value):
    """Return a stable numeric snapshot. Zero denotes an unset weight."""
    if isinstance(value, Weight):
        value = value._value
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Service weight must be an integer Weight")
    if not 1 <= value <= 255:
        raise ValueError("Service weight must be between 1 and 255")
    return int(value)


# Existing service policies use these numeric presets.
Weight_Unset = 0
Weight_Lowest = 1
Weight_Lower = 2
Weight_Low = 3
Weight_Normal = 4
Weight_TimeSensitive = 255
