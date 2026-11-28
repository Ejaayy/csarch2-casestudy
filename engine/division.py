"""Cabinet 03: non-restoring division.

Owner: Cabinet 03.   Done when: python -m unittest tests.test_division passes.

Spec (Machine 1, item 2)
  Input : dividend and divisor in decimal (converted to binary internally) OR
          binary, and a data size n (bits)
  Output: the step-by-step solution and the final result

Hand-solved example to check your trace against (n = 4, 11 / 3):
     A     Q     action
     00000 1011  initialize
     00001 011_  cycle 1: shift
     11110 0110  cycle 1: A - M, Q0 = 0
     11100 110_  cycle 2: shift
     11111 1100  cycle 2: A + M, Q0 = 0
     11111 100_  cycle 3: shift
     00010 1001  cycle 3: A + M, Q0 = 1
     00101 001_  cycle 4: shift
     00010 0011  cycle 4: A - M, Q0 = 1
     -> quotient 0011 = 3, remainder 00010 = 2

run() only reads the input and checks its syntax. Everything else is yours.
"""

from __future__ import annotations

from .common import EngineError, Trace, parse_bits, parse_operand, success  # noqa: F401


def run(payload: dict) -> dict:
    """Website input: {"dividend": "11", "divisor": "3", "format": "decimal", "bits": "4"}."""
    bits = parse_bits(payload.get("bits", ""))
    fmt = payload.get("format", "decimal")
    dividend = parse_operand(payload.get("dividend", ""), fmt)
    divisor = parse_operand(payload.get("divisor", ""), fmt)
    return divide(dividend, divisor, fmt, bits)


def divide(dividend: int | str, divisor: int | str, fmt: str, bits: int) -> dict:
    """Return success(result, trace).

    Operands: an int when fmt == "decimal", a string of 0/1 digits when
    fmt == "binary". Converting them to registers, checking that they fit, and
    rejecting division by zero are your job. Raise EngineError("<friendly
    message>") for invalid input. Negative operands: see team decision D2.

    Required result format:

        {
          "bits": <n as an int>,
          "dividend":  {"decimal": "<str>", "binary": "<n-bit 0/1 string>"},
          "divisor":   {"decimal": "<str>", "binary": "<n-bit 0/1 string>"},
          "quotient":  {"decimal": "<str>", "binary": "<n-bit 0/1 string>"},
          "remainder": {"decimal": "<str>", "binary": "<n-bit 0/1 string>"},
          "corrected": <bool: True if the final remainder correction ran>
        }

    Required trace: Trace(columns=["A", "Q", "M"]) with one row per line of
    the example above (1 + 2n rows), plus one more row if the correction ran.
    A and M are shown n + 1 bits wide; show the empty Q0 slot after a shift as "_".
    """
    raise NotImplementedError("division.divide() - Cabinet 03")
