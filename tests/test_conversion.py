"""Cabinet 01 acceptance tests. These fail until conversion.convert() is written.

Run:  python -m unittest tests.test_conversion -v
"""

import unittest

from engine import api

# (value, bits, expected unsigned binary or None if out of range, expected signed binary or None)
CASES = [
    # normal
    (5, 8, "00000101", "00000101"),
    (100, 8, "01100100", "01100100"),
    (-5, 8, None, "11111011"),
    (0, 8, "00000000", "00000000"),
    # range edges
    (127, 8, "01111111", "01111111"),
    (128, 8, "10000000", None),
    (255, 8, "11111111", None),
    (256, 8, None, None),
    (-1, 8, None, "11111111"),
    (-128, 8, None, "10000000"),
    (-129, 8, None, None),
    # smallest data size
    (1, 2, "01", "01"),
    (2, 2, "10", None),
    (3, 2, "11", None),
    (-2, 2, None, "10"),
    (-3, 2, None, None),
    # 64 bits and beyond
    (2**64 - 1, 64, "1" * 64, None),
    (-(2**63), 64, None, "1" + "0" * 63),
    (2**100, 101, "1" + "0" * 100, None),
    (-(2**100), 101, None, "1" + "0" * 100),
]


class ConversionTests(unittest.TestCase):
    def test_cases(self):
        for value, bits, unsigned, signed in CASES:
            with self.subTest(value=value, bits=bits):
                response = api.call("convert", {"value": str(value), "bits": str(bits)})
                self.assertTrue(response["ok"], response["error"])
                result = response["result"]
                self.assertEqual(result["value"], str(value))
                for key, expected in (("unsigned", unsigned), ("signed", signed)):
                    part = result[key]
                    self.assertEqual(part["ok"], expected is not None, key)
                    self.assertEqual(part["binary"], expected, key)
                    if expected is None:
                        self.assertTrue(part["error"], f"{key} needs an error message")

    def test_ranges_reported_as_strings(self):
        result = api.call("convert", {"value": "0", "bits": "8"})["result"]
        self.assertEqual((result["unsigned"]["min"], result["unsigned"]["max"]), ("0", "255"))
        self.assertEqual((result["signed"]["min"], result["signed"]["max"]), ("-128", "127"))

    def test_bad_input(self):
        for payload in [
            {"value": "1.5", "bits": "8"},
            {"value": "abc", "bits": "8"},
            {"value": "", "bits": "8"},
            {"value": "5", "bits": "1"},
            {"value": "5", "bits": "x"},
        ]:
            with self.subTest(payload=payload):
                response = api.call("convert", payload)
                self.assertFalse(response["ok"])
                self.assertNotIn("Internal error", response["error"])


if __name__ == "__main__":
    unittest.main()
