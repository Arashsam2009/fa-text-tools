"""Persian formatting of numbers for display."""

from __future__ import annotations
from decimal import Decimal, InvalidOperation

from .digits import to_persian_digits

_THOUSANDS = "\u066c"  # ٬ Arabic thousands separator
_DECIMAL = "\u066b"  # ٫ Arabic decimal separator


def format_number_fa(value: int | float | Decimal | str, *, decimals: int | None = None) -> str:
    """Format *value* with Persian digits and thousands separators.

    Uses the Persian thousands separator ``٬`` and decimal separator
    ``٫``. Integers are shown without a fractional part. Floats and
    ``Decimal`` values keep their significant fractional digits
    (trailing zeros are trimmed) unless ``decimals`` is given, in
    which case exactly that many fractional digits are shown
    (``decimals=0`` rounds to a whole number).

    A numeric string is accepted too, including one written with
    Persian digits. Booleans are rejected even though ``bool`` is an
    ``int`` subclass in Python.

    Raises:
        TypeError: for unsupported types (including ``bool``).
        ValueError: for non-numeric strings or negative ``decimals``.

    >>> format_number_fa(1234567)
    '۱٬۲۳۴٬۵۶۷'
    >>> format_number_fa(1234.5)
    '۱٬۲۳۴٫۵'
    >>> format_number_fa(-2500)
    '-۲٬۵۰۰'
    """
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal, str)):
        raise TypeError(f"value must be int, float, Decimal, or str, got {type(value).__name__}")
    if decimals is not None and decimals < 0:
        raise ValueError("decimals must be >= 0")

    if isinstance(value, str):
        cleaned = value.strip().replace(",", "").replace(_THOUSANDS, "")
        cleaned = cleaned.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
        cleaned = cleaned.replace(_DECIMAL, ".")
        try:
            number = Decimal(cleaned)
        except InvalidOperation:
            raise ValueError(f"not a number: {value!r}") from None
    elif isinstance(value, float):
        # Go through str() so 0.1 stays "0.1", not its binary expansion.
        number = Decimal(str(value))
    else:
        number = Decimal(value)

    if not number.is_finite():
        raise ValueError(f"cannot format non-finite number: {value!r}")

    if decimals is not None:
        text = f"{number:,.{decimals}f}"
    elif number == number.to_integral_value():
        text = f"{int(number):,}"
    else:
        text = f"{number.normalize():f}"
        whole, _, fraction = text.partition(".")
        sign = ""
        if whole.startswith("-"):
            sign, whole = "-", whole[1:]
        grouped = f"{int(whole):,}" if whole else "0"
        text = f"{sign}{grouped}.{fraction}"

    text = text.replace(",", _THOUSANDS).replace(".", _DECIMAL)
    return to_persian_digits(text)
