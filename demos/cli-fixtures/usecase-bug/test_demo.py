"""Comparison: naive code-mirroring test vs true use-case test."""
import unittest
from split_bill import split_bill_buggy, split_bill_fixed


class NaiveCodeMirrorTest(unittest.TestCase):
    """BAD: passes on buggy code because it only checks shape & easy divisible input."""

    def test_split_even_amount(self):
        result = split_bill_buggy(9000, 3)
        self.assertEqual(result, [3000, 3000, 3000])

    def test_returns_a_list(self):
        # Weak assertion: misses that $100 / 3 loses 1 cent!
        result = split_bill_buggy(10000, 3)
        self.assertEqual(len(result), 3)


class UseCaseTest(unittest.TestCase):
    """GOOD: derived from the real-world use case (money must never disappear)."""

    def test_indivisible_amount_preserves_every_cent(self):
        shares = split_bill_fixed(10000, 3)
        self.assertEqual(sum(shares), 10000)
        self.assertEqual(shares, [3334, 3333, 3333])
        self.assertLessEqual(max(shares) - min(shares), 1)

    def test_zero_total_gives_everyone_zero(self):
        self.assertEqual(split_bill_fixed(0, 3), [0, 0, 0])

    def test_rejects_zero_or_negative_people(self):
        for bad_people in (0, -2):
            with self.subTest(people=bad_people):
                with self.assertRaises(ValueError):
                    split_bill_fixed(1000, bad_people)

    def test_rejects_negative_total(self):
        with self.assertRaises(ValueError):
            split_bill_fixed(-500, 2)


if __name__ == "__main__":
    unittest.main()
