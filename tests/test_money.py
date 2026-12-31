"""Reading and writing money, in piastres, without a float anywhere."""

import unittest

from moneysplit.money import MoneyProblem, format_piastres, parse


class ParseTests(unittest.TestCase):
    def test_whole_pounds(self):
        self.assertEqual(parse("100"), 10000)
        self.assertEqual(parse("0"), 0)

    def test_piastres(self):
        self.assertEqual(parse("100.50"), 10050)
        self.assertEqual(parse("100.5"), 10050)
        self.assertEqual(parse("0.07"), 7)

    def test_thousands_separators(self):
        self.assertEqual(parse("1,250.50"), 125050)
        self.assertEqual(parse("1,000,000"), 100000000)

    def test_arabic_indic_digits_and_the_arabic_decimal_separator(self):
        self.assertEqual(parse("١٢٥٠٫٥٠"), 125050)
        self.assertEqual(parse("١٠٠"), 10000)

    def test_a_currency_word_is_ignored(self):
        self.assertEqual(parse("EGP 100"), 10000)
        self.assertEqual(parse("100 ج.م"), 10000)

    def test_a_minus_sign_is_a_refund(self):
        self.assertEqual(parse("-100.50"), -10050)

    def test_three_decimal_places_are_refused_rather_than_rounded(self):
        with self.assertRaises(MoneyProblem) as caught:
            parse("1,250.505")
        self.assertIn("3 decimal places", str(caught.exception))

    def test_something_that_is_not_an_amount_is_refused(self):
        for text in ["", "   ", "abc", "100..5", "1.2.3", "١٢٣٫٤٥٦"]:
            with self.subTest(text=text):
                with self.assertRaises(MoneyProblem):
                    parse(text)


class FormatTests(unittest.TestCase):
    def test_two_decimal_places_and_thousands_separators(self):
        self.assertEqual(format_piastres(10000), "100.00")
        self.assertEqual(format_piastres(7), "0.07")
        self.assertEqual(format_piastres(125050), "1,250.50")

    def test_the_sign_is_kept(self):
        self.assertEqual(format_piastres(-10050), "-100.50")

    def test_parsing_a_formatted_amount_gives_the_same_piastres(self):
        for piastres in [0, 1, 7, 99, 100, 10050, 125050, -10050, 999999999]:
            with self.subTest(piastres=piastres):
                self.assertEqual(parse(format_piastres(piastres)), piastres)


if __name__ == "__main__":
    unittest.main()
