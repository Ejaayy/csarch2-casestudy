"""Tests for the shared plumbing (these already pass)."""

import json
import unittest

from engine import api
from engine.common import EngineError, Trace, parse_binary, parse_bits, parse_decimal, parse_operand, success


class ParsingTests(unittest.TestCase):
    def test_decimal(self):
        self.assertEqual(parse_decimal("42"), 42)
        self.assertEqual(parse_decimal(" -7 "), -7)
        self.assertEqual(parse_decimal("+0012"), 12)
        for bad in ["", "1.5", "abc", "--1", "1e3"]:
            with self.assertRaises(EngineError):
                parse_decimal(bad)

    def test_binary(self):
        self.assertEqual(parse_binary("0b1010 0001"), "10100001")
        self.assertEqual(parse_binary("0011"), "0011")
        for bad in ["", "1021", "abc", "0b"]:
            with self.assertRaises(EngineError):
                parse_binary(bad)

    def test_bits(self):
        self.assertEqual(parse_bits("8"), 8)
        for bad in ["1", "0", "-4", "abc", "2.5", "99999"]:
            with self.assertRaises(EngineError):
                parse_bits(bad)

    def test_operand(self):
        self.assertEqual(parse_operand("13", "decimal"), 13)
        self.assertEqual(parse_operand("1101", "binary"), "1101")
        with self.assertRaises(EngineError):
            parse_operand("13", "octal")


class ResponseTests(unittest.TestCase):
    def test_trace_and_success(self):
        trace = Trace(["A", "Q"])
        trace.add("Initialize", "A <- 0", {"A": "0000", "Q": "1011"}, highlight=["A"])
        response = success({"answer": "1"}, trace)
        self.assertTrue(response["ok"])
        self.assertEqual(response["columns"], ["A", "Q"])
        self.assertEqual(response["steps"][0]["highlight"], ["A"])
        json.dumps(response)  # must be JSON-serializable

    def test_unknown_operation(self):
        self.assertFalse(api.call("teleport", {})["ok"])

    def test_dispatch_returns_json(self):
        response = json.loads(api.dispatch("convert", json.dumps({"value": "1.5", "bits": "8"})))
        self.assertFalse(response["ok"])
        self.assertIn("not a whole decimal number", response["error"])


if __name__ == "__main__":
    unittest.main()
