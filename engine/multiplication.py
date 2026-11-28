"""Cabinet 02: sequential circuit binary multiplier.

Owner: Cabinet 02.   Done when: python -m unittest tests.test_multiplication passes.

Spec (Machine 1, item 2)
  Input : two operands in decimal (converted to binary internally) OR binary,
          and a data size n (bits)
  Output: the step-by-step solution and the final result

Hand-solved example to check your trace against (n = 4, 13 x 11):
     C A    Q     action
     0 0000 1011  initialize
     0 1101 1011  cycle 1: Q0=1, add
     0 0110 1101  cycle 1: shift
     1 0011 1101  cycle 2: Q0=1, add
     0 1001 1110  cycle 2: shift
     0 1001 1110  cycle 3: Q0=0, no add
     0 0100 1111  cycle 3: shift
     1 0001 1111  cycle 4: Q0=1, add
     0 1000 1111  cycle 4: shift      -> product 1000 1111 = 143

run() only reads the input and checks its syntax. Everything else is yours.
"""

from __future__ import annotations

from .common import EngineError, Trace, parse_bits, parse_operand, success  # noqa: F401


def run(payload: dict) -> dict:
    """Website input: {"multiplicand": "13", "multiplier": "11", "format": "decimal", "bits": "4"}."""
    bits = parse_bits(payload.get("bits", ""))
    fmt = payload.get("format", "decimal")
    multiplicand = parse_operand(payload.get("multiplicand", ""), fmt)
    multiplier = parse_operand(payload.get("multiplier", ""), fmt)
    return multiply(multiplicand, multiplier, fmt, bits)


def multiply(multiplicand: int | str, multiplier: int | str, fmt: str, bits: int) -> dict:
    """Return success(result, trace).

    Operands: an int when fmt == "decimal", a string of 0/1 digits when
    fmt == "binary". Converting them to n-bit registers and checking that they
    fit is your job. Raise EngineError("<friendly message>") for invalid operands.
    Negative operands: see team decision D2.

    Required result format:

        {
          "bits": <n as an int>,
          "multiplicand": {"decimal": "<str>", "binary": "<n-bit 0/1 string>"},
          "multiplier":   {"decimal": "<str>", "binary": "<n-bit 0/1 string>"},
          "product":      {"decimal": "<str>", "binary": "<2n-bit 0/1 string>"}
        }

    Required trace: Trace(columns=["C", "A", "Q", "M"]) with one row per line of
    the example above: initialize, then for each cycle the add/no-add row and
    the shift row (1 + 2n rows). Register cells are 0/1 strings with no spaces.
    """
    raise NotImplementedError("multiplication.multiply() - Cabinet 02")
