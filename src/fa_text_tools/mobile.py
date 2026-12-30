"""Validation and normalization of Iranian mobile numbers."""

from __future__ import annotations
import re

from .digits import to_english_digits

_SEPARATORS = re.compile(r"[\s\-().]+")


def _national_part(value: object) -> str | None:
    """Return the 10-digit national part, or None if not a valid mobile."""
    if not isinstance(value, str):
        return None
    text = _SEPARATORS.sub("", to_english_digits(value.strip()))
    if text.startswith("+98"):
        national = text[3:]
    elif text.startswith("0098"):
        national = text[4:]
    elif text.startswith("98") and len(text) == 12:
        national = text[2:]
    elif text.startswith("0"):
        national = text[1:]
    else:
        national = text
    # A national mobile part is exactly 10 digits and starts with 9.
    if len(national) == 10 and national.isdigit() and national.startswith("9"):
        return national
    return None


def normalize_ir_mobile(value: str) -> str:
    """Normalize an Iranian mobile number to ``+98`` international format.

    Accepted input forms (spaces, dashes, dots, and parentheses are
    ignored, and Persian/Arabic-Indic digits are understood):

    * ``09xxxxxxxxx`` (national format)
    * ``+98 9xxxxxxxxx`` (international format)
    * ``0098 9xxxxxxxxx`` (international call prefix)
    * ``989xxxxxxxxx`` and bare ``9xxxxxxxxx`` (lenient extras)

    The national part must be exactly 10 digits starting with ``9``;
    landlines and short numbers are rejected.

    Raises:
        ValueError: if *value* is not a valid Iranian mobile number.

    >>> normalize_ir_mobile("۰۹۱۲ ۳۴۵ ۶۷۸۹")
    '+989123456789'
    """
    national = _national_part(value)
    if national is None:
        raise ValueError(f"not a valid Iranian mobile number: {value!r}")
    return "+98" + national


def is_valid_ir_mobile(value: object) -> bool:
    """Return True if *value* is a valid Iranian mobile number.

    Accepts the same forms as :func:`normalize_ir_mobile` and never
    raises — non-string input simply returns False.

    >>> is_valid_ir_mobile("+98-912-345-6789")
    True
    >>> is_valid_ir_mobile("02112345678")
    False
    """
    return _national_part(value) is not None
