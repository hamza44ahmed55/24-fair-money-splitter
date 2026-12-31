"""The properties that hold for every amount and every group of people.

An example test says "100 pounds three ways gives 33.34, 33.33, 33.33". A
property test says "whatever the amount and however many people, the shares add
back to the amount, nobody is more than a piastre from their exact share, and the
order of the list does not change anybody's answer" - and then tries a thousand
random cases to break that claim. A property that survives is worth more than an
example that passes, because it covers the cases nobody thought to write down.
"""

import random
import unittest

from moneysplit.money import format_piastres, parse
from moneysplit.split import split

RANDOM_CASES = 1000


def a_bill(rng):
    """A total in piastres: from nothing to ten thousand pounds, either sign."""
    piastres = rng.randint(0, 1_000_000)
    return -piastres if rng.random() < 0.2 else piastres


def a_group(rng):
    """Between one and twelve people with distinct names and small weights."""
    size = rng.randint(1, 12)
    names = [f"Person {index}" for index in range(1, size + 1)]
    weights = [rng.choice([0, 1, 1, 1, 2, 3]) for _ in names]
    if sum(weights) == 0:
        weights[0] = 1
    return names, weights


class SplitProperties(unittest.TestCase):
    def test_the_shares_always_add_back_to_the_amount(self):
        rng = random.Random(20261231)
        for _ in range(RANDOM_CASES):
            total = a_bill(rng)
            names, weights = a_group(rng)
            with self.subTest(total=total, names=names, weights=weights):
                shares = split(total, names, weights)
                self.assertEqual(sum(share.piastres for share in shares), total)

    def test_nobody_is_more_than_one_piastre_from_their_exact_share(self):
        rng = random.Random(7)
        for _ in range(RANDOM_CASES):
            total = a_bill(rng)
            names, weights = a_group(rng)
            with self.subTest(total=total, weights=weights):
                for share in split(total, names, weights):
                    self.assertLess(abs(share.piastres - share.exact), 1)

    def test_the_order_of_the_list_changes_nobody_s_answer(self):
        rng = random.Random(11)
        for _ in range(200):
            total = a_bill(rng)
            names, weights = a_group(rng)
            pairs = list(zip(names, weights))
            rng.shuffle(pairs)
            with self.subTest(total=total):
                first = {share.name: share.piastres for share in split(total, names, weights)}
                second = {share.name: share.piastres for share in split(total, [p[0] for p in pairs], [p[1] for p in pairs])}
                self.assertEqual(first, second)

    def test_equal_weights_never_differ_by_more_than_a_piastre(self):
        rng = random.Random(3)
        for _ in range(200):
            total = a_bill(rng)
            names, _ = a_group(rng)
            with self.subTest(total=total, size=len(names)):
                amounts = [share.piastres for share in split(total, names)]
                self.assertLessEqual(max(amounts) - min(amounts), 1)

    def test_a_refund_splits_like_the_bill_upside_down(self):
        rng = random.Random(5)
        for _ in range(200):
            total = a_bill(rng)
            names, weights = a_group(rng)
            with self.subTest(total=total):
                forward = [share.piastres for share in split(total, names, weights)]
                backward = [share.piastres for share in split(-total, names, weights)]
                self.assertEqual(forward, [-value for value in backward])

    def test_nobody_pays_less_than_nothing(self):
        rng = random.Random(13)
        for _ in range(300):
            total = rng.randint(0, 100000)
            names, weights = a_group(rng)
            with self.subTest(total=total):
                self.assertTrue(all(share.piastres >= 0 for share in split(total, names, weights)))

    def test_a_person_with_a_zero_weight_never_pays(self):
        rng = random.Random(17)
        for _ in range(200):
            total = a_bill(rng)
            names, weights = a_group(rng)
            with self.subTest(total=total, weights=weights):
                for share in split(total, names, weights):
                    if share.weight == 0:
                        self.assertEqual(share.piastres, 0)

    def test_the_marks_match_the_piastres_that_were_handed_out(self):
        rng = random.Random(23)
        for _ in range(300):
            total = a_bill(rng)
            names, weights = a_group(rng)
            with self.subTest(total=total, weights=weights):
                shares = split(total, names, weights)
                handed_out = abs(total) - sum(int(abs(share.exact)) for share in shares)
                marked = sum(1 for share in shares if share.paid_extra)
                self.assertEqual(marked, handed_out)

    def test_the_formatted_shares_parse_back_to_the_same_piastres(self):
        rng = random.Random(19)
        for _ in range(300):
            total = a_bill(rng)
            names, weights = a_group(rng)
            with self.subTest(total=total):
                for share in split(total, names, weights):
                    self.assertEqual(parse(format_piastres(share.piastres)), share.piastres)


if __name__ == "__main__":
    unittest.main()
