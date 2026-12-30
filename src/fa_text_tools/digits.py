"""Digit conversion helpers for Persian, Arabic-Indic, and English digits."""

_PERSIAN = "۰۱۲۳۴۵۶۷۸۹"  # U+06F0..U+06F9
_ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"  # U+0660..U+0669
_ENGLISH = "0123456789"

_TO_PERSIAN = str.maketrans(_ENGLISH + _ARABIC_INDIC, _PERSIAN + _PERSIAN)
_TO_ENGLISH = str.maketrans(_PERSIAN + _ARABIC_INDIC, _ENGLISH + _ENGLISH)


def _require_str(value: object, name: str = "text") -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str, got {type(value).__name__}")
    return value


def to_persian_digits(text: str) -> str:
    """Convert English and Arabic-Indic digits in *text* to Persian digits.

    Non-digit characters are left unchanged.

    >>> to_persian_digits("سال 1403 و ١٤٠٣")
    'سال ۱۴۰۳ و ۱۴۰۳'
    """
    return _require_str(text).translate(_TO_PERSIAN)


def to_english_digits(text: str) -> str:
    """Convert Persian and Arabic-Indic digits in *text* to English digits.

    Non-digit characters are left unchanged.

    >>> to_english_digits("کد ۱۲۳ و ٤٥٦")
    'کد 123 و 456'
    """
    return _require_str(text).translate(_TO_ENGLISH)
