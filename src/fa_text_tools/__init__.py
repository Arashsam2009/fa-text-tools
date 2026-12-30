"""fa-text-tools: small, dependency-free utilities for Persian text.

Public API:

* :func:`normalize_fa` — standardize Arabic-script Persian text
* :func:`to_persian_digits` / :func:`to_english_digits`
* :func:`slugify_fa` — ASCII URL slugs from Persian titles
* :func:`normalize_ir_mobile` / :func:`is_valid_ir_mobile`
* :func:`format_number_fa` — Persian digit/number formatting
* :func:`gregorian_to_jalali` / :func:`jalali_to_gregorian`
* :func:`is_jalali_leap_year` / :func:`jalali_month_days`
"""

from .digits import to_english_digits, to_persian_digits
from .jalali import (
    gregorian_to_jalali,
    is_jalali_leap_year,
    jalali_month_days,
    jalali_to_gregorian,
)
from .mobile import is_valid_ir_mobile, normalize_ir_mobile
from .normalize import normalize_fa
from .numbers import format_number_fa
from .slugify import slugify_fa

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "normalize_fa",
    "to_persian_digits",
    "to_english_digits",
    "slugify_fa",
    "normalize_ir_mobile",
    "is_valid_ir_mobile",
    "format_number_fa",
    "gregorian_to_jalali",
    "jalali_to_gregorian",
    "is_jalali_leap_year",
    "jalali_month_days",
]
