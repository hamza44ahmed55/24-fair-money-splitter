"""Examples of the split, before the properties that cover everything else."""

import unittest
from fractions import Fraction

from moneysplit.split import SplitProblem, share_text, split


class EqualSplitTests(unittest.TestCase):
    def test_three_ways_leaves_nothing_behind(self):
        shares = split(10000, ["Ali", "Sara", "Mona"])
        self.assertEqual(sum(share.piastres for share in shares), 10000)
        self.assertEqual([share.piastres for share in shares], [3334, 3333, 3333])

    def test_the_odd_piastre_goes_to_the_same_person_whatever_the_order(self):
        first = split(10000, ["Ali", "Sara", "Mona"])
        second = split(10000, ["Mona", "Ali", "Sara"])
        by_name = {share.name: share.piastres for share in first}
        self.assertEqual(by_name, {share.name: share.piastres for share in second})

    def test_one_person_gets_everything(self):
        self.assertEqual([share.piastres for share in split(12345, ["Ali"])], [12345])

    def test_a_total_of_zero_gives_everybody_zero(self):
        self.assertEqual([share.piastres for share in split(0, ["Ali", "Sara"])], [0, 0])


class WeightedSplitTests(unittest.TestCase):
    def test_two_shares_pays_twice(self):
        shares = split(10000, ["Ali", "Sara", "Mona"], [1, 2, 1])
        self.assertEqual({share.name: share.piastres for share in shares}, {"Ali": 2500, "Sara": 5000, "Mona": 2500})

    def test_a_zero_weight_pays_nothing(self):
        shares = split(10000, ["Ali", "Sara"], [1, 0])
        self.assertEqual({share.name: share.piastres for share in shares}, {"Ali": 10000, "Sara": 0})

    def test_the_exact_share_is_kept_for_the_explanation(self):
        shares = split(10000, ["Ali", "Sara", "Mona"])
        self.assertEqual(shares[0].exact, Fraction(10000, 3))
        self.assertTrue(shares[0].paid_extra)


class RefusalTests(unittest.TestCase):
    def test_nobody_to_split_between(self):
        with self.assertRaises(SplitProblem):
            split(100, [])

    def test_two_people_with_the_same_name(self):
        with self.assertRaises(SplitProblem):
            split(100, ["Ali", "Ali"])

    def test_a_name_that_is_blank(self):
        with self.assertRaises(SplitProblem):
            split(100, ["Ali", "  "])

    def test_a_negative_weight(self):
        with self.assertRaises(SplitProblem):
            split(100, ["Ali", "Sara"], [1, -1])

    def test_every_weight_zero(self):
        with self.assertRaises(SplitProblem):
            split(100, ["Ali", "Sara"], [0, 0])

    def test_a_fractional_total(self):
        with self.assertRaises(SplitProblem):
            split(100.5, ["Ali"])

    def test_more_weights_than_people(self):
        with self.assertRaises(SplitProblem):
            split(100, ["Ali"], [1, 1])

    def test_a_true_is_not_an_amount(self):
        with self.assertRaises(SplitProblem):
            split(True, ["Ali"])

    def test_a_true_is_not_a_weight(self):
        with self.assertRaises(SplitProblem):
            split(100, ["Ali", "Sara"], [True, 1])

    def test_a_number_and_the_same_number_as_text_are_the_same_person(self):
        with self.assertRaises(SplitProblem):
            split(100, [1, "1"])

    def test_names_are_read_as_text(self):
        shares = split(100, [1, 2])
        self.assertEqual([share.name for share in shares], ["1", "2"])

    def test_an_empty_group_has_nothing_to_print(self):
        self.assertEqual(share_text([]), "")


if __name__ == "__main__":
    unittest.main()
