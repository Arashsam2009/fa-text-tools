import unittest

from fa_text_tools import normalize_fa, to_english_digits, to_persian_digits

ZWNJ = "\u200c"


class TestNormalizeFa(unittest.TestCase):
    def test_arabic_letters_become_persian(self):
        self.assertEqual(normalize_fa("كتابي"), "کتابی")
        self.assertEqual(normalize_fa("مدرسة"), "مدرسه")
        self.assertEqual(normalize_fa("أحمد"), "احمد")

    def test_prefix_and_suffix_get_zwnj(self):
        self.assertEqual(normalize_fa("مي خواهم"), f"می{ZWNJ}خواهم")
        self.assertEqual(normalize_fa("نمی شود"), f"نمی{ZWNJ}شود")
        self.assertEqual(normalize_fa("کتاب ها"), f"کتاب{ZWNJ}ها")
        self.assertEqual(normalize_fa("خانه های ما"), f"خانه{ZWNJ}های ما")

    def test_existing_zwnj_spacing_cleaned(self):
        self.assertEqual(normalize_fa(f"می {ZWNJ} شود"), f"می{ZWNJ}شود")
        self.assertEqual(normalize_fa(f"می{ZWNJ}{ZWNJ}شود"), f"می{ZWNJ}شود")

    def test_diacritics_and_tatweel_removed_by_default(self):
        self.assertEqual(normalize_fa("سَلامٌ"), "سلام")
        self.assertEqual(normalize_fa("کتـــاب"), "کتاب")

    def test_diacritics_and_tatweel_can_be_kept(self):
        self.assertEqual(normalize_fa("سَلام", remove_diacritics=False), "سَلام")
        self.assertEqual(normalize_fa("کتــاب", remove_tatweel=False), "کتــاب")

    def test_arabic_indic_digits_become_persian_english_digits_kept(self):
        self.assertEqual(normalize_fa("سال ١٤٠٣"), "سال ۱۴۰۳")
        self.assertEqual(normalize_fa("مدل 123"), "مدل 123")

    def test_spacing_and_punctuation(self):
        self.assertEqual(normalize_fa("  سلام   ،  دنیا ؟ "), "سلام، دنیا؟")
        self.assertEqual(normalize_fa("خط یک\n  خط دو  "), "خط یک\nخط دو")

    def test_empty_and_type_errors(self):
        self.assertEqual(normalize_fa(""), "")
        with self.assertRaises(TypeError):
            normalize_fa(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            normalize_fa(123)  # type: ignore[arg-type]


class TestDigits(unittest.TestCase):
    def test_to_persian_digits(self):
        self.assertEqual(to_persian_digits("0123456789"), "۰۱۲۳۴۵۶۷۸۹")
        self.assertEqual(to_persian_digits("٠١٢٣٤٥٦٧٨٩"), "۰۱۲۳۴۵۶۷۸۹")
        self.assertEqual(to_persian_digits("بدون عدد"), "بدون عدد")
        self.assertEqual(to_persian_digits(""), "")

    def test_to_english_digits(self):
        self.assertEqual(to_english_digits("۰۱۲۳۴۵۶۷۸۹"), "0123456789")
        self.assertEqual(to_english_digits("٠١٢٣٤٥٦٧٨٩"), "0123456789")
        self.assertEqual(to_english_digits("کد ۱۲۳"), "کد 123")

    def test_round_trip(self):
        self.assertEqual(to_english_digits(to_persian_digits("1403")), "1403")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            to_persian_digits(1403)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            to_english_digits(None)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
