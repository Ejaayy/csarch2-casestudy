"""Cabinet 03 acceptance tests. These fail until division.divide() is written.

Run:  python -m unittest tests.test_division -v
"""

import unittest

from engine import api

# (dividend, divisor, bits)
CASES = [
    (11, 3, 4),  # worked example in division.py
    (14, 3, 4),  # needs the final remainder correction
    (15, 1, 4),  # divisor 1
    (7, 7, 4),  # equal operands
    (0, 5, 4),  # zero dividend
    (1, 15, 4),  # divisor larger than dividend
    (3, 2, 2),  # smallest data size
    (200, 13, 8),
    (2**64 - 1, 10, 64),  # 64 bits
    (2**80 - 7, 2**40 + 1, 81),  # beyond 64
]


def run(a, b, bits, fmt="decimal"):
    return api.call("divide", {"dividend": a, "divisor": b, "format": fmt, "bits": str(bits)})


class DivisionTests(unittest.TestCase):
    def test_results(self):
        for a, b, bits in CASES:
            with self.subTest(a=a, b=b, bits=bits):
                response = run(str(a), str(b), bits)
                self.assertTrue(response["ok"], response["error"])
                result = response["result"]
                q, r = divmod(a, b)
                self.assertEqual(result["quotient"]["decimal"], str(q))
                self.assertEqual(result["remainder"]["decimal"], str(r))
                self.assertEqual(result["quotient"]["binary"], format(q, f"0{bits}b"))
                expected_steps = 1 + 2 * bits + (1 if result["corrected"] else 0)
                self.assertEqual(len(response["steps"]), expected_steps)

    def test_correction_flag(self):
        self.assertFalse(run("11", "3", 4)["result"]["corrected"])
        self.assertTrue(run("14", "3", 4)["result"]["corrected"])  # remainder needs restoring

    def test_trace_shape(self):
        response = run("11", "3", 4)
        self.assertEqual(response["columns"], ["A", "Q", "M"])
        steps = response["steps"]
        self.assertEqual(steps[0]["registers"], {"A": "00000", "Q": "1011", "M": "00011"})
        # rows from the worked example in division.py
        self.assertEqual(steps[2]["registers"]["A"], "11110")
        self.assertEqual(steps[2]["registers"]["Q"], "0110")
        self.assertEqual(steps[-1]["registers"]["A"], "00010")
        self.assertEqual(steps[-1]["registers"]["Q"], "0011")

    def test_binary_input(self):
        response = run("1011", "11", 4, fmt="binary")
        self.assertTrue(response["ok"], response["error"])
        self.assertEqual(response["result"]["quotient"]["decimal"], "3")

    def test_division_by_zero(self):
        response = run("9", "0", 4)
        self.assertFalse(response["ok"])
        self.assertIn("zero", response["error"].lower())

    def test_bad_input(self):
        # "-4" assumes unsigned operands (team decision D2); update it if the team picks signed.
        for args in [("16", "1", 4), ("-4", "2", 4), ("1", "2.5", 4), ("10101", "1", 4, "binary")]:
            with self.subTest(args=args):
                response = run(*args)
                self.assertFalse(response["ok"])
                self.assertNotIn("Internal error", response["error"])


if __name__ == "__main__":
    unittest.main()
