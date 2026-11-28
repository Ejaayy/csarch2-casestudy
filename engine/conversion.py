"""Cabinet 01: decimal -> unsigned and signed binary.

Owner: Cabinet 01.   Done when: python -m unittest tests.test_conversion passes.

Spec (Machine 1, item 1)
  Input : a decimal number and a data size (2 bits to 64 bits and beyond)
  Output: BOTH the unsigned and the signed binary representation, each with its
          own out-of-bounds error check. One can fail while the other succeeds.

run() only reads the input and checks its syntax. Everything else is yours.
"""

from __future__ import annotations

from .common import EngineError, Trace, parse_bits, parse_decimal, success  # noqa: F401


def run(payload: dict) -> dict:
    """Website input: {"value": "-5", "bits": "8"} (values arrive as strings)."""
    value = parse_decimal(payload.get("value", ""))
    bits = parse_bits(payload.get("bits", ""))
    return convert(value, bits)


def convert(value: int, bits: int) -> dict:
    """Return success(result, trace).

    Required result format (the website and tests read these exact keys):

        {
          "value": "<value as a string>",
          "bits": <bits as an int>,
          "unsigned": {"ok": bool, "binary": "<bits-wide 0/1 string>" or None,
                       "min": "<smallest allowed value>", "max": "<largest allowed value>",
                       "error": "<message>" or None},
          "signed":   { same keys as "unsigned" }
        }

    * "binary" is the full fixed-width word with no spaces (the website groups it).
    * When a representation is out of range: ok False, binary None, error set.
    * All numbers inside the result are strings except "bits".

    Steps (recommended for the video): record your working with a Trace,
    e.g. columns ["Quotient", "Remainder"].
    """
    raise NotImplementedError("conversion.convert() - Cabinet 01")
