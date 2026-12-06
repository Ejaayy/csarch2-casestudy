"""Cabinet 02 acceptance tests: sequential circuit binary multiplier (signed, with Q-1).

Run:  python -m unittest tests.test_multiplication -v
"""

import unittest

from engine import api

# (multiplicand, multiplier, bits)
CASES = [
    (5, -3, 4),  # worked example in multiplication.py
    (-5, 3, 4),
    (-5, -3, 4),  # negative x negative = positive
    (5, 3, 4),
    (0, -7, 4),  # zero operand
    (-6, 0, 4),
    (7, 7, 4),  # largest positive values
    (-8, 7, 4),  # most negative multiplicand
    (7, -8, 4),  # most negative multiplier
    (-8, -8, 4),  # most negative x most negative
    (-1, -1, 2),  # smallest data size
    (-2, -2, 2),
    (1, -2, 2),
    (-128, 127, 8),
    (-(2**63), -(2**63), 64),  # 64 bits
    (2**63 - 1, -(2**63), 64),
    (-(2**70) + 3, 2**69 + 5, 72),  # beyond 64
]


def run(a, b, bits, fmt="decimal"):
    return api.call("multiply", {"multiplicand": a, "multiplier": b, "format": fmt, "bits": str(bits)})


def twos(value, width):
    """Expected two's complement text, used only to check answers."""
    return format(value % (1 << width), f"0{width}b")


class MultiplicationTests(unittest.TestCase):
    def test_products(self):
        for a, b, bits in CASES:
            with self.subTest(a=a, b=b, bits=bits):
                response = run(str(a), str(b), bits)
                self.assertTrue(response["ok"], response["error"])
                result = response["result"]
                self.assertEqual(result["bits"], bits)
                self.assertEqual(result["multiplicand"], {"decimal": str(a), "binary": twos(a, bits)})
                self.assertEqual(result["multiplier"], {"decimal": str(b), "binary": twos(b, bits)})
                self.assertEqual(result["product"], {"decimal": str(a * b), "binary": twos(a * b, 2 * bits)})

    def test_every_pair_small_sizes(self):
        wrong = []
        for bits in (2, 3, 4):
            low, high = -(1 << (bits - 1)), (1 << (bits - 1)) - 1
            for a in range(low, high + 1):
                for b in range(low, high + 1):
                    response = run(str(a), str(b), bits)
                    got = response["result"]["product"]["decimal"] if response["ok"] else response["error"]
                    if got != str(a * b):
                        wrong.append(f"{a} x {b} ({bits} bits): got {got}, expected {a * b}")
        self.assertEqual(wrong[:10], [], f"{len(wrong)} wrong products; first ones shown")

    def test_trace_shape(self):
        response = run("5", "-3", 4)
        self.assertEqual(response["columns"], ["A", "Q", "Q-1", "M"])
        steps = response["steps"]
        self.assertEqual(len(steps), 1 + 2 * 4, "initialize + (operation, shift) per cycle")
        # every row of the worked example in multiplication.py
        expected = [
            ("0000", "1101", "0"),
            ("1011", "1101", "0"),
            ("1101", "1110", "1"),
            ("0010", "1110", "1"),
            ("0001", "0111", "0"),
            ("1100", "0111", "0"),
            ("1110", "0011", "1"),
            ("1110", "0011", "1"),
            ("1111", "0001", "1"),
        ]
        for index, (a, q, q_1) in enumerate(expected):
            with self.subTest(row=index):
                self.assertEqual(steps[index]["registers"], {"A": a, "Q": q, "Q-1": q_1, "M": "0101"})

    def test_binary_input(self):
        # read as 4-bit two's complement: 0101 = 5, 1101 = -3
        response = run("0101", "1101", 4, fmt="binary")
        self.assertTrue(response["ok"], response["error"])
        self.assertEqual(response["result"]["product"]["decimal"], "-15")

        # 1000 = -8, 0111 = 7
        response = run("1000", "0111", 4, fmt="binary")
        self.assertTrue(response["ok"], response["error"])
        self.assertEqual(response["result"]["product"]["decimal"], "-56")

    def test_short_binary_is_zero_padded(self):
        # "101" at 4 bits is 0101 = +5, not -3
        response = run("101", "11", 4, fmt="binary")
        self.assertTrue(response["ok"], response["error"])
        self.assertEqual(response["result"]["multiplicand"]["binary"], "0101")
        self.assertEqual(response["result"]["product"]["decimal"], "15")

    def test_bad_input(self):
        for args in [
            ("8", "1", 4),  # above 4-bit signed range
            ("1", "-9", 4),  # below 4-bit signed range
            ("10101", "1", 4, "binary"),  # longer than 4 bits
            ("12", "x", 4),
        ]:
            with self.subTest(args=args):
                response = run(*args)
                self.assertFalse(response["ok"])
                self.assertNotIn("Internal error", response["error"])


if __name__ == "__main__":
    unittest.main()
