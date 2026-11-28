"""Cabinet 02 acceptance tests. These fail until multiplication.multiply() is written.

Run:  python -m unittest tests.test_multiplication -v
"""

import unittest

from engine import api

# (multiplicand, multiplier, bits)
CASES = [
    (13, 11, 4),  # worked example in multiplication.py
    (5, 3, 4),
    (0, 7, 4),  # zero operand
    (9, 0, 4),
    (1, 1, 2),  # smallest data size
    (3, 3, 2),
    (15, 15, 4),  # largest values, carry on every add
    (255, 255, 8),
    (2**64 - 1, 2**64 - 1, 64),  # 64 bits
    (2**70 + 3, 2**69 + 5, 72),  # beyond 64
]


def run(a, b, bits, fmt="decimal"):
    return api.call("multiply", {"multiplicand": a, "multiplier": b, "format": fmt, "bits": str(bits)})


class MultiplicationTests(unittest.TestCase):
    def test_products(self):
        for a, b, bits in CASES:
            with self.subTest(a=a, b=b, bits=bits):
                response = run(str(a), str(b), bits)
                self.assertTrue(response["ok"], response["error"])
                product = response["result"]["product"]
                self.assertEqual(product["decimal"], str(a * b))
                self.assertEqual(product["binary"], format(a * b, f"0{2 * bits}b"))

    def test_trace_shape(self):
        response = run("13", "11", 4)
        self.assertEqual(response["columns"], ["C", "A", "Q", "M"])
        steps = response["steps"]
        self.assertEqual(len(steps), 1 + 2 * 4, "initialize + (add/no-add, shift) per cycle")
        self.assertEqual(steps[0]["registers"], {"C": "0", "A": "0000", "Q": "1011", "M": "1101"})
        # rows from the worked example in multiplication.py
        self.assertEqual(steps[1]["registers"]["A"], "1101")
        self.assertEqual(steps[3]["registers"]["C"] + steps[3]["registers"]["A"], "10011")
        last = steps[-1]["registers"]
        self.assertEqual(last["A"] + last["Q"], "10001111")

    def test_binary_input(self):
        response = run("1101", "1011", 4, fmt="binary")
        self.assertTrue(response["ok"], response["error"])
        self.assertEqual(response["result"]["product"]["decimal"], "143")

    def test_bad_input(self):
        # "-1" assumes unsigned operands (team decision D2); update it if the team picks signed.
        for args in [("16", "1", 4), ("1", "-1", 4), ("10101", "1", 4, "binary"), ("12", "x", 4)]:
            with self.subTest(args=args):
                response = run(*args)
                self.assertFalse(response["ok"])
                self.assertNotIn("Internal error", response["error"])


if __name__ == "__main__":
    unittest.main()
