import unittest
from decimal import Decimal

from fa_text_tools import format_number_fa, is_valid_ir_mobile, normalize_ir_mobile

EXPECTED = "+989123456789"


class TestMobile(unittest.TestCase):
    def test_accepted_forms_all_normalize_the_same(self):
        forms = [
            "09123456789",
            "0912 345 6789",
            "0912-345-6789",
            "+989123456789",
            "+98 912 345 6789",
            "+98-912-345-6789",
            "00989123456789",
            "0098 912 345 6789",
            "989123456789",
            "9123456789",
            "۰۹۱۲۳۴۵۶۷۸۹",       # Persian digits
            "٠٩١٢٣٤٥٦٧٨٩",       # Arabic-Indic digits
            "(0912) 345.6789",
        ]
        for form in forms:
            with self.subTest(form=form):
                self.assertEqual(normalize_ir_mobile(form), EXPECTED)
                self.assertTrue(is_valid_ir_mobile(form))

    def test_invalid_numbers_rejected(self):
        invalid = [
            "",
            "0912345678",        # too short
            "091234567890",      # too long
            "08123456789",       # national part does not start with 9
            "02112345678",       # Tehran landline, not a mobile
            "+98912345678",      # too short after country code
            "+9891234567890",    # too long after country code
            "+441234567890",     # wrong country
            "0912-345-678a",     # letters
            "شماره من",
        ]
        for value in invalid:
            with self.subTest(value=value):
                self.assertFalse(is_valid_ir_mobile(value))
                with self.assertRaises(ValueError):
                    normalize_ir_mobile(value)

    def test_non_string_input(self):
        self.assertFalse(is_valid_ir_mobile(None))
        self.assertFalse(is_valid_ir_mobile(9123456789))
        with self.assertRaises(ValueError):
            normalize_ir_mobile(None)  # type: ignore[arg-type]


class TestFormatNumberFa(unittest.TestCase):
    def test_integers(self):
        self.assertEqual(format_number_fa(0), "۰")
        self.assertEqual(format_number_fa(999), "۹۹۹")
        self.assertEqual(format_number_fa(1234567), "۱٬۲۳۴٬۵۶۷")
        self.assertEqual(format_number_fa(-2500), "-۲٬۵۰۰")

    def test_floats_and_decimals(self):
        self.assertEqual(format_number_fa(1234.5), "۱٬۲۳۴٫۵")
        self.assertEqual(format_number_fa(0.1), "۰٫۱")
        self.assertEqual(format_number_fa(Decimal("1000000.25")), "۱٬۰۰۰٬۰۰۰٫۲۵")
        self.assertEqual(format_number_fa(1234.0), "۱٬۲۳۴")

    def test_fixed_decimals(self):
        self.assertEqual(format_number_fa(1234.567, decimals=2), "۱٬۲۳۴٫۵۷")
        self.assertEqual(format_number_fa(1234.5, decimals=3), "۱٬۲۳۴٫۵۰۰")
        self.assertEqual(format_number_fa(1234.6, decimals=0), "۱٬۲۳۵")

    def test_numeric_strings(self):
        self.assertEqual(format_number_fa("12345"), "۱۲٬۳۴۵")
        self.assertEqual(format_number_fa("۱۲۳۴۵"), "۱۲٬۳۴۵")

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            format_number_fa(True)
        with self.assertRaises(TypeError):
            format_number_fa(None)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            format_number_fa("abc")
        with self.assertRaises(ValueError):
            format_number_fa(float("inf"))
        with self.assertRaises(ValueError):
            format_number_fa(1, decimals=-1)


if __name__ == "__main__":
    unittest.main()
