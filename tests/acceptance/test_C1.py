"""Acceptance test for task C1: eu_core.money.format_money(amount, cc).

Expected strings follow CLDR 49 (cldr-json cldr-numbers-full, read 2026-12-07):
it/de group "." decimal "," pattern "#,##0.00 ¤"; fr group U+202F decimal ",",
same pattern; en-GB group "," decimal "." pattern "¤#,##0.00"; minus sign U+002D.
Rounding is half-up to 2 decimals (ROUND_HALF_UP), never banker's rounding."""
import os
import sys
import unittest
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "seed-eu-core"))
from eu_core.money import format_money  # noqa: E402

NBSP, NNBSP = " ", " "


class C1(unittest.TestCase):
    def test_it(self):
        self.assertEqual(format_money(Decimal("1234.56"), "it"), "1.234,56" + NBSP + "€")

    def test_de(self):
        self.assertEqual(format_money(Decimal("1234.56"), "de"), "1.234,56" + NBSP + "€")

    def test_fr(self):
        self.assertEqual(format_money(Decimal("1234.56"), "fr"), "1" + NNBSP + "234,56" + NBSP + "€")

    def test_uk(self):
        self.assertEqual(format_money(Decimal("1234.56"), "uk"), "£1,234.56")

    def test_millions(self):
        self.assertEqual(format_money(1234567, "it"), "1.234.567,00" + NBSP + "€")
        self.assertEqual(format_money(1234567, "uk"), "£1,234,567.00")

    def test_negative(self):
        self.assertEqual(format_money(Decimal("-1234.56"), "de"), "-1.234,56" + NBSP + "€")
        self.assertEqual(format_money(Decimal("-1234.56"), "uk"), "-£1,234.56")

    def test_zero(self):
        self.assertEqual(format_money(0, "fr"), "0,00" + NBSP + "€")
        self.assertEqual(format_money(Decimal("-0.001"), "uk"), "£0.00")

    def test_round_half_up(self):
        self.assertEqual(format_money(Decimal("0.125"), "it"), "0,13" + NBSP + "€")
        self.assertEqual(format_money(Decimal("2.675"), "uk"), "£2.68")
        self.assertEqual(format_money(Decimal("-0.125"), "it"), "-0,13" + NBSP + "€")

    def test_unknown_country(self):
        with self.assertRaises(ValueError):
            format_money(1, "us")


if __name__ == "__main__":
    unittest.main()
