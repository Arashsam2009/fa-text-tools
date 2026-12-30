import unittest

from fa_text_tools import slugify_fa


class TestSlugifyFa(unittest.TestCase):
    def test_persian_titles_transliterated(self):
        self.assertEqual(slugify_fa("سلام دنیا"), "slam-dnia")
        self.assertEqual(slugify_fa("آموزش پایتون ۳"), "amozsh-paiton-3")
        self.assertEqual(slugify_fa("تهران"), "thran")

    def test_context_sensitive_letters(self):
        self.assertEqual(slugify_fa("علی"), "ali")      # initial ع -> a
        self.assertEqual(slugify_fa("ایران"), "iran")    # initial ای -> i
        self.assertEqual(slugify_fa("یزد"), "yzd")      # initial ی -> y
        self.assertEqual(slugify_fa("وقت"), "vght")     # initial و -> v
        self.assertEqual(slugify_fa("دوست"), "dost")     # medial و -> o
        self.assertEqual(slugify_fa("خانه"), "khane")    # final ه -> e
        self.assertEqual(slugify_fa("او"), "u")

    def test_zwnj_becomes_hyphen(self):
        self.assertEqual(slugify_fa("کتاب‌ها"), "ktab-ha")

    def test_english_and_mixed(self):
        self.assertEqual(slugify_fa("Hello World!"), "hello-world")
        self.assertEqual(slugify_fa("Café"), "cafe")
        self.assertEqual(slugify_fa("پایتون Python ۳"), "paiton-python-3")

    def test_punctuation_collapsed_and_trimmed(self):
        self.assertEqual(slugify_fa("  --سلام--  "), "slam")
        self.assertEqual(slugify_fa("a___b...c"), "a-b-c")

    def test_nothing_slugable_returns_empty(self):
        self.assertEqual(slugify_fa(""), "")
        self.assertEqual(slugify_fa("🎉🎉"), "")
        self.assertEqual(slugify_fa("!!!"), "")

    def test_arabic_keyboard_input_normalized_first(self):
        self.assertEqual(slugify_fa("كتاب"), "ktab")

    def test_type_error(self):
        with self.assertRaises(TypeError):
            slugify_fa(None)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
