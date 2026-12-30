"""Normalization of Persian text typed with Arabic keyboard layouts."""

import re

from .digits import _require_str

ZWNJ = "\u200c"

# Arabic-script letters that have a distinct Persian form.
_LETTER_MAP = str.maketrans(
    {
        "ي": "ی",  # Arabic yeh -> Persian yeh
        "ى": "ی",  # alef maksura -> Persian yeh
        "ك": "ک",  # Arabic kaf -> Persian kaf (keheh)
        "ة": "ه",  # teh marbuta -> heh (the usual Persian rendering)
        "أ": "ا",
        "إ": "ا",
        "ٱ": "ا",
        "ؤ": "و",
        "ۀ": "هٔ",  # heh with hamza above, written as heh + hamza
        "ھ": "ه",  # heh doachashmee
        "ے": "ی",  # bari yeh
    }
)

# Tatweel (kashida) and Arabic vowel marks / diacritics.
_TATWEEL = "\u0640"
_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670]")

# Common verb prefixes and plural/possessive suffixes that take a ZWNJ
# instead of a plain space in standard Persian orthography.
_PREFIX_SPACE = re.compile(r"(?<!\S)(نمی|می)[ \t]+(?=\S)")
_SUFFIX_SPACE = re.compile(r"(?<=\S)[ \t]+(هایی|های|ها)(?=$|[\s\u200c،؛؟!.:\u061b])")
_SPACE_AROUND_ZWNJ = re.compile(r"[ \t]*\u200c[ \t]*")
_REPEATED_ZWNJ = re.compile(r"\u200c{2,}")
_SPACE_BEFORE_PUNCT = re.compile(r"[ \t]+([،؛؟!.:\u061b])")
_HORIZONTAL_SPACE = re.compile(r"[ \t\u00a0]+")


def normalize_fa(
    text: str,
    *,
    remove_diacritics: bool = True,
    remove_tatweel: bool = True,
) -> str:
    """Normalize Persian *text* to a consistent, standard form.

    What it does, in order:

    * Arabic letters are mapped to their Persian equivalents:
      ``ي``/``ى`` -> ``ی``, ``ك`` -> ``ک``, ``ة`` -> ``ه``,
      ``أ``/``إ``/``ٱ`` -> ``ا``, ``ؤ`` -> ``و``.
    * Arabic-Indic digits (``٠١٢٣٤٥٦٧٨٩``) become Persian digits
      (``۰۱۲۳۴۵۶۷۸۹``). English digits are left as-is, so mixed
      identifiers such as model numbers are not silently rewritten.
      Use :func:`fa_text_tools.to_persian_digits` if you want every
      digit converted.
    * Tatweel (``ـ``) is removed unless ``remove_tatweel=False``.
    * Arabic diacritics (fatha, damma, shadda, ...) are removed
      unless ``remove_diacritics=False``.
    * ZWNJ spacing basics: spaces around an existing ZWNJ are
      removed, repeated ZWNJs collapse to one, a space after the
      verb prefixes ``می``/``نمی`` becomes a ZWNJ, and a space
      before the suffixes ``ها``/``های``/``هایی`` becomes a ZWNJ.
    * Runs of spaces/tabs/non-breaking spaces collapse to one space,
      spaces before Persian/Latin punctuation (``،؛؟!.:``) are
      removed, and each line is stripped. Newlines are preserved.

    This is a light, predictable cleanup — not a spell checker. It
    does not guess missing ZWNJs inside words (``میشود`` stays as-is)
    and does not change word choice.

    >>> normalize_fa("مي خواهم كتاب ها را بخوانم")
    'می‌خواهم کتاب‌ها را بخوانم'
    """
    text = _require_str(text)
    text = text.translate(_LETTER_MAP)
    # Arabic-Indic digits only; English digits stay untouched here.
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹"))
    if remove_tatweel:
        text = text.replace(_TATWEEL, "")
    if remove_diacritics:
        text = _DIACRITICS.sub("", text)

    text = _SPACE_AROUND_ZWNJ.sub(ZWNJ, text)
    text = _REPEATED_ZWNJ.sub(ZWNJ, text)
    text = _PREFIX_SPACE.sub(lambda m: m.group(1) + ZWNJ, text)
    text = _SUFFIX_SPACE.sub(lambda m: ZWNJ + m.group(1), text)
    text = _SPACE_BEFORE_PUNCT.sub(r"\1", text)

    lines = [_HORIZONTAL_SPACE.sub(" ", line).strip() for line in text.split("\n")]
    return "\n".join(lines)
