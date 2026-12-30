"""URL slugs for Persian (and mixed Persian/English) titles.

Choice made here: Persian letters are *transliterated to Latin* so the
result is a plain ASCII slug suitable for URLs, file names, and IDs.
The transliteration is deterministic and approximate — Persian script
does not write short vowels, so ``تهران`` becomes ``thran``, not
``tehran``. It is meant for stable identifiers, not for linguistic
transcription.
"""

import re
import unicodedata

from .digits import _require_str, to_english_digits
from .normalize import normalize_fa

# One-to-one letter map. Context-sensitive letters (و, ی, ه, ع) are
# handled in _transliterate_word instead of this table.
_LETTERS = {
    "ا": "a",
    "آ": "a",
    "ب": "b",
    "پ": "p",
    "ت": "t",
    "ث": "s",
    "ج": "j",
    "چ": "ch",
    "ح": "h",
    "خ": "kh",
    "د": "d",
    "ذ": "z",
    "ر": "r",
    "ز": "z",
    "ژ": "zh",
    "س": "s",
    "ش": "sh",
    "ص": "s",
    "ض": "z",
    "ط": "t",
    "ظ": "z",
    "غ": "gh",
    "ف": "f",
    "ق": "gh",
    "ک": "k",
    "گ": "g",
    "ل": "l",
    "م": "m",
    "ن": "n",
    "ئ": "i",
    "ء": "",
    "ٔ": "",
}

_NON_SLUG = re.compile(r"[^a-z0-9]+")


def _transliterate_word(word: str) -> str:
    """Transliterate one whitespace/ZWNJ-delimited word."""
    # Word-initial ای / او are pronounced i / u, not a-i / a-o.
    if word.startswith("ای"):
        prefix, word = "i", word[2:]
    elif word == "او":
        return "u"
    else:
        prefix = ""

    out = [prefix]
    last = len(word) - 1
    for i, ch in enumerate(word):
        if ch == "و":
            # Initial و is a consonant (v); elsewhere it is a vowel (o).
            out.append("v" if i == 0 and not prefix else "o")
        elif ch == "ی":
            # Initial ی is a consonant (y); elsewhere a vowel (i).
            out.append("y" if i == 0 and not prefix else "i")
        elif ch == "ه":
            # Final ه is usually pronounced e (خانه -> khane).
            out.append("e" if i == last and i > 0 else "h")
        elif ch == "ع":
            # Initial ع carries a vowel (علی -> ali); elsewhere silent.
            out.append("a" if i == 0 and not prefix else "")
        elif ch in _LETTERS:
            out.append(_LETTERS[ch])
        else:
            out.append(ch)
    return "".join(out)


def slugify_fa(text: str) -> str:
    """Return an ASCII, hyphen-separated slug for *text*.

    Persian letters are transliterated (see module docstring for the
    approximation involved), Persian/Arabic-Indic digits become English
    digits, Latin text is lowercased with accents stripped, and every
    run of other characters (spaces, ZWNJ, punctuation, emoji, ...)
    becomes a single hyphen. Leading/trailing hyphens are removed.

    If nothing slug-able remains (for example, emoji-only input), an
    empty string is returned so the caller can choose its own fallback.

    >>> slugify_fa("سلام دنیا")
    'slam-dnia'
    >>> slugify_fa("آموزش پایتون ۳")
    'amozsh-paiton-3'
    """
    text = _require_str(text)
    text = normalize_fa(text)
    text = to_english_digits(text)
    # Split on whitespace and ZWNJ so word-position rules can apply.
    words = re.split(r"[\s\u200c]+", text)
    text = "-".join(_transliterate_word(word) for word in words if word)
    # Strip Latin accents (é -> e) and lowercase.
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = _NON_SLUG.sub("-", text.lower())
    return text.strip("-")
