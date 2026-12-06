"""Cabinet 03: non-restoring division.

Owner: Cabinet 03.   Done when: python -m unittest tests.test_division passes.

Spec (Machine 1, item 2)
  Input : dividend and divisor in decimal (converted to binary internally) OR
          binary, and a data size n (bits)
  Output: the step-by-step solution and the final result

Hand-solved example to check a sample against (n = 4, 11 / 3):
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

run() only reads the input and checks its syntax.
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
    fmt == "binary". Raise EngineError("<friendly
    message>") for invalid input. Negative operands: rejected

    Required result format:

        {
          "bits": <2n + 1, the width of A:Q (A is n + 1 bits)>,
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

    trace = Trace(columns=["A", "Q", "M"])

    # Binary input to int
    dividend_val = int(dividend, 2) if fmt != "decimal" and isinstance(dividend, str) else dividend
    divisor_val = int(divisor, 2) if fmt != "decimal" and isinstance(divisor, str) else divisor

    if divisor_val == 0:
        raise EngineError("Division by zero")

    if dividend_val < 0 or divisor_val < 0:
        raise EngineError("Negative value")

    n = bits
    n_op = n + 1          # A and M width (extra sign bit)
    n_total = 2 * n + 1   # A:Q width
    corrected = False

    mask = (1 << n) - 1           # Binary masking of operators
    mask_a = (1 << (n + 1)) - 1   # Binary masking of A
    sign_bit_a = 1 << n           # Sign bit of A

    if dividend_val > mask or divisor_val > mask:
      raise EngineError(f"Both operands must fit in {n} unsigned bits.")  

    dividend = dividend_val & mask
    divisor = divisor_val & mask

    A = 0 & mask_a    # n-bit accumulator
    Q = dividend      # n-bit quotient register
    M = divisor       # n-bit divisor

    trace.add(
        "Init",
        "Initialize values for Q, M, and A",
        { 
            "A": f"{A:0{n_op}b}", 
            "Q": f"{Q:0{n}b}", 
            "M": f"{M:0{n_op}b}" 
        },
        highlight=["A", "Q"]
    )

    for i in range(n):
        cycle_no = i + 1

        # Sign of A before shift
        was_negative = bool(A & sign_bit_a)

        # Shift AQ left
        msb_q = (Q >> (n - 1)) & 1
        A = ((A << 1) | msb_q) & mask_a
        Q = (Q << 1) & mask

        trace.add(
            f"{cycle_no} shift",
            f"Shift left of AQ for cycle count {cycle_no}",
            { 
                "A": f"{A:0{n_op}b}", 
                "Q": f"{Q:0{n}b}"[:-1] + "_", 
                "M": f"{M:0{n_op}b}" 
            },
            highlight=["A", "Q"]
        )

        # A < 0: add M, else subtract
        if was_negative:
            A = (A + M) & mask_a
            op = "A + M"
        else:
            A = (A - M) & mask_a
            op  = "A - M"

        # Q0 = ~A
        Q0 = 0 if A & sign_bit_a else 1
        Q |= Q0

        trace.add(
            f"{cycle_no} {op}",
            f"Operation of cycle count {cycle_no} = {op}; Q0 = {Q0}",
            { 
                "A": f"{A:0{n_op}b}", 
                "Q": f"{Q:0{n}b}", 
                "M": f"{M:0{n_op}b}" 
            },
            highlight=["A", "Q"]
        ) 

    # correction: A < 0 at the end, add M back
    if A & sign_bit_a:
        A = (A + M) & mask_a
        corrected = True

        trace.add(
            "Correct",
            "Correction of A",
            { 
                "A": f"{A:0{n_op}b}", 
                "Q": f"{Q:0{n}b}", 
                "M": f"{M:0{n_op}b}" 
            },
            highlight=["A", "Q"]
        )

    result = {
        "bits": n_total,
        "dividend": { "decimal": str(dividend), "binary": f"{dividend:0{n}b}" },
        "divisor": { "decimal": str(divisor), "binary": f"{divisor:0{n}b}" },
        "quotient": { "decimal": str(Q), "binary": f"{Q:0{n}b}" },
        "remainder": { "decimal": str(A), "binary": f"{A:0{n_op}b}" },
        "corrected": corrected
    }

    return success(result, trace)
