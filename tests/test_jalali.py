import datetime
import unittest

from fa_text_tools import (
    gregorian_to_jalali,
    is_jalali_leap_year,
    jalali_month_days,
    jalali_to_gregorian,
)

# Independently known anchor dates: (Gregorian, Jalali).
ANCHORS = [
    ((2024, 3, 20), (1403, 1, 1)),    # Nowruz 1403
    ((2025, 3, 21), (1404, 1, 1)),    # Nowruz 1404
    ((1979, 2, 11), (1357, 11, 22)),  # 22 Bahman 1357
    ((2023, 3, 21), (1402, 1, 1)),    # Nowruz 1402
    ((2021, 3, 21), (1400, 1, 1)),    # Nowruz 1400
    ((2000, 1, 1), (1378, 10, 11)),
    ((2024, 2, 29), (1402, 12, 10)),  # Gregorian leap day
]


class TestJalaliAnchors(unittest.TestCase):
    def test_gregorian_to_jalali_anchors(self):
        for gregorian, jalali in ANCHORS:
            with self.subTest(gregorian=gregorian):
                self.assertEqual(gregorian_to_jalali(*gregorian), jalali)

    def test_jalali_to_gregorian_anchors(self):
        for gregorian, jalali in ANCHORS:
            with self.subTest(jalali=jalali):
                self.assertEqual(jalali_to_gregorian(*jalali), gregorian)

    def test_accepts_date_and_tuple(self):
        self.assertEqual(gregorian_to_jalali(datetime.date(2024, 3, 20)), (1403, 1, 1))
        self.assertEqual(gregorian_to_jalali((2024, 3, 20)), (1403, 1, 1))
        self.assertEqual(jalali_to_gregorian((1403, 1, 1)), (2024, 3, 20))


class TestJalaliRoundTrip(unittest.TestCase):
    def test_round_trip_across_two_centuries(self):
        # Sample the 1st and 15th of every Gregorian month, 1900..2100.
        for year in range(1900, 2101):
            for month in range(1, 13):
                for day in (1, 15):
                    jalali = gregorian_to_jalali(year, month, day)
                    self.assertEqual(
                        jalali_to_gregorian(*jalali),
                        (year, month, day),
                        f"round trip failed for {year}-{month:02d}-{day:02d}",
                    )

    def test_consecutive_days_around_nowruz(self):
        self.assertEqual(gregorian_to_jalali(2024, 3, 19), (1402, 12, 29))
        self.assertEqual(gregorian_to_jalali(2025, 3, 20), (1403, 12, 30))  # 1403 is leap


class TestJalaliLeapYears(unittest.TestCase):
    def test_known_leap_years(self):
        for year in (1395, 1399, 1403, 1408):
            with self.subTest(year=year):
                self.assertTrue(is_jalali_leap_year(year))
        for year in (1400, 1401, 1402, 1404, 1405):
            with self.subTest(year=year):
                self.assertFalse(is_jalali_leap_year(year))

    def test_month_days(self):
        self.assertEqual([jalali_month_days(1403, m) for m in range(1, 7)], [31] * 6)
        self.assertEqual([jalali_month_days(1403, m) for m in range(7, 12)], [30] * 5)
        self.assertEqual(jalali_month_days(1403, 12), 30)  # leap year
        self.assertEqual(jalali_month_days(1404, 12), 29)
        with self.assertRaises(ValueError):
            jalali_month_days(1403, 13)


class TestJalaliInvalid(unittest.TestCase):
    def test_invalid_jalali_dates(self):
        with self.assertRaises(ValueError):
            jalali_to_gregorian(1404, 12, 30)  # Esfand 30 in a non-leap year
        with self.assertRaises(ValueError):
            jalali_to_gregorian(1403, 13, 1)
        with self.assertRaises(ValueError):
            jalali_to_gregorian(1403, 7, 31)   # month 7 has 30 days
        with self.assertRaises(ValueError):
            jalali_to_gregorian(1403, 1, 0)

    def test_invalid_gregorian_dates(self):
        with self.assertRaises(ValueError):
            gregorian_to_jalali(2023, 2, 29)   # 2023 is not a Gregorian leap year
        with self.assertRaises(ValueError):
            gregorian_to_jalali(2024, 13, 1)

    def test_missing_arguments(self):
        with self.assertRaises(TypeError):
            gregorian_to_jalali(2024)  # type: ignore[call-arg]
        with self.assertRaises(TypeError):
            jalali_to_gregorian(1403)  # type: ignore[call-arg]


if __name__ == "__main__":
    unittest.main()
