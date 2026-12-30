"""Jalali (Persian) <-> Gregorian calendar conversion.

This implements the arithmetic Jalali calendar: the year starts on
Farvardin 1, which falls on March 20 or 21 of the Gregorian year
``jalali_year + 621``, and leap years follow the well-known cycle
described by Ahmad Birashk, in which the pattern of 33-year sub-cycles
resets at a fixed list of "break" years. Converting through Julian
day numbers keeps both directions exact inverses of each other.

The conversion is validated in the test suite against independently
known dates, including:

* 2024-03-20 = 1403-01-01
* 2025-03-21 = 1404-01-01
* 1979-02-11 = 1357-11-22

Supported Jalali years are -61 to 3177, which covers any realistic
historical or future date a caller will pass.
"""

from __future__ import annotations

import datetime

# Jalali years at which the 33-year leap sub-cycle restarts.
_BREAKS = (
    -61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635,
    2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178,
)

_MIN_JALALI_YEAR = _BREAKS[0]
_MAX_JALALI_YEAR = _BREAKS[-1] - 1


def _div(a: int, b: int) -> int:
    """Integer division truncated toward zero (calendar-math style)."""
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def _mod(a: int, b: int) -> int:
    """Remainder matching :func:`_div` (sign follows the dividend)."""
    return a - _div(a, b) * b


def _jalali_year_info(jy: int) -> tuple[int, int, int]:
    """Return (leap_code, gregorian_year, march_day) for Jalali year *jy*.

    ``leap_code`` is 0 when *jy* itself is a leap year; otherwise it is
    the number of years since the last leap year (1..4). Farvardin 1
    of *jy* falls on March ``march_day`` of ``gregorian_year``.
    """
    if not _MIN_JALALI_YEAR <= jy <= _MAX_JALALI_YEAR:
        raise ValueError(
            f"Jalali year out of supported range "
            f"({_MIN_JALALI_YEAR}..{_MAX_JALALI_YEAR}): {jy}"
        )
    gregorian_year = jy + 621
    leap_jalali = -14
    previous_break = _BREAKS[0]
    jump = 0
    for break_year in _BREAKS[1:]:
        jump = break_year - previous_break
        if jy < break_year:
            break
        leap_jalali += _div(jump, 33) * 8 + _div(_mod(jump, 33), 4)
        previous_break = break_year

    years_into_cycle = jy - previous_break
    leap_jalali += _div(years_into_cycle, 33) * 8 + _div(_mod(years_into_cycle, 33) + 3, 4)
    if _mod(jump, 33) == 4 and jump - years_into_cycle == 4:
        leap_jalali += 1

    leap_gregorian = (
        _div(gregorian_year, 4)
        - _div((_div(gregorian_year, 100) + 1) * 3, 4)
        - 150
    )
    march_day = 20 + leap_jalali - leap_gregorian

    # Position within the current leap pattern, for the leap code.
    n = years_into_cycle
    if jump - n < 6:
        n = n - jump + _div(jump + 4, 33) * 33
    leap_code = _mod(_mod(n + 1, 33) - 1, 4)
    if leap_code == -1:
        leap_code = 4
    return leap_code, gregorian_year, march_day


def _gregorian_to_jdn(gy: int, gm: int, gd: int) -> int:
    """Julian day number of a Gregorian date."""
    d = (
        _div((gy + _div(gm - 8, 6) + 100100) * 1461, 4)
        + _div(153 * _mod(gm + 9, 12) + 2, 5)
        + gd
        - 34840408
    )
    d -= _div(_div(gy + 100100 + _div(gm - 8, 6), 100) * 3, 4) - 752
    return d


def _jdn_to_gregorian(jdn: int) -> tuple[int, int, int]:
    """Gregorian (year, month, day) of a Julian day number."""
    j = 4 * jdn + 139361631
    j += _div(_div(4 * jdn + 183187720, 146097) * 3, 4) * 4 - 3908
    i = _div(_mod(j, 1461), 4) * 5 + 308
    gd = _div(_mod(i, 153), 5) + 1
    gm = _mod(_div(i, 153), 12) + 1
    gy = _div(j, 1461) - 100100 + _div(8 - gm, 6)
    return gy, gm, gd


def _jalali_to_jdn(jy: int, jm: int, jd: int) -> int:
    """Julian day number of a Jalali date (assumed valid)."""
    _, gy, march_day = _jalali_year_info(jy)
    return (
        _gregorian_to_jdn(gy, 3, march_day)
        + (jm - 1) * 31
        - _div(jm, 7) * (jm - 7)
        + jd
        - 1
    )


def _jdn_to_jalali(jdn: int) -> tuple[int, int, int]:
    """Jalali (year, month, day) of a Julian day number."""
    gy = _jdn_to_gregorian(jdn)[0]
    jy = gy - 621
    leap_code, _, march_day = _jalali_year_info(jy)
    first_day = _gregorian_to_jdn(gy, 3, march_day)
    k = jdn - first_day
    if k >= 0:
        if k <= 185:
            # First six months have 31 days each.
            return jy, 1 + _div(k, 31), _mod(k, 31) + 1
        k -= 186
    else:
        # The date belongs to the previous Jalali year.
        jy -= 1
        k += 179
        if leap_code == 1:
            # Previous year was a leap year.
            k += 1
    # Remaining months have 30 days each (Esfand handled by the offset).
    return jy, 7 + _div(k, 30), _mod(k, 30) + 1


def is_jalali_leap_year(year: int) -> bool:
    """Return True if Jalali *year* is a leap year (Esfand has 30 days).

    >>> is_jalali_leap_year(1403)
    True
    >>> is_jalali_leap_year(1404)
    False
    """
    return _jalali_year_info(year)[0] == 0


def jalali_month_days(year: int, month: int) -> int:
    """Return the number of days in Jalali *month* of *year*."""
    if not 1 <= month <= 12:
        raise ValueError(f"Jalali month must be 1..12, got {month}")
    if month <= 6:
        return 31
    if month <= 11:
        return 30
    return 30 if is_jalali_leap_year(year) else 29


def gregorian_to_jalali(
    date_or_year: datetime.date | tuple[int, int, int] | int,
    month: int | None = None,
    day: int | None = None,
) -> tuple[int, int, int]:
    """Convert a Gregorian date to a Jalali ``(year, month, day)`` tuple.

    Accepts a ``datetime.date``, a ``(year, month, day)`` tuple, or
    three separate integers.

    >>> gregorian_to_jalali(2024, 3, 20)
    (1403, 1, 1)
    """
    if isinstance(date_or_year, datetime.date):
        gy, gm, gd = date_or_year.year, date_or_year.month, date_or_year.day
    elif isinstance(date_or_year, tuple):
        gy, gm, gd = date_or_year
    else:
        if month is None or day is None:
            raise TypeError("pass a date, a (year, month, day) tuple, or year, month, day")
        gy, gm, gd = date_or_year, month, day
    # datetime validates the Gregorian date (month range, leap days...).
    datetime.date(gy, gm, gd)
    return _jdn_to_jalali(_gregorian_to_jdn(gy, gm, gd))


def jalali_to_gregorian(
    date_or_year: tuple[int, int, int] | int,
    month: int | None = None,
    day: int | None = None,
) -> tuple[int, int, int]:
    """Convert a Jalali date to a Gregorian ``(year, month, day)`` tuple.

    Accepts a ``(year, month, day)`` tuple or three separate integers.
    Invalid Jalali dates (for example Esfand 30 in a non-leap year)
    raise ``ValueError``.

    >>> jalali_to_gregorian(1403, 1, 1)
    (2024, 3, 20)
    """
    if isinstance(date_or_year, tuple):
        jy, jm, jd = date_or_year
    else:
        if month is None or day is None:
            raise TypeError("pass a (year, month, day) tuple or year, month, day")
        jy, jm, jd = date_or_year, month, day
    if not 1 <= jd <= jalali_month_days(jy, jm):
        raise ValueError(f"invalid Jalali date: {jy}-{jm:02d}-{jd:02d}")
    return _jdn_to_gregorian(_jalali_to_jdn(jy, jm, jd))
