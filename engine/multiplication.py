"""Cabinet 02: sequential circuit binary multiplier (signed, with Q-1).

Owner: Cabinet 02.   Done when: python -m unittest tests.test_multiplication passes.

Spec (Machine 1, item 2)
  Input : two operands in decimal (converted to binary internally) OR binary,
          and a data size n (bits)
  Output: the step-by-step solution and the final result

Team decision D2: operands are SIGNED (two's complement). Registers are
A, Q, Q-1 and M; there is no C register.

Example to check :
     A    Q    Q-1  M     action
     0000 1101 0    0101  initialize
     1011 1101 0          cycle 1: Q0 Q-1 = 10, A - M
     1101 1110 1          cycle 1: shift
     0010 1110 1          cycle 2: Q0 Q-1 = 01, A + M
     0001 0111 0          cycle 2: shift
     1100 0111 0          cycle 3: Q0 Q-1 = 10, A - M
     1110 0011 1          cycle 3: shift
     1110 0011 1          cycle 4: Q0 Q-1 = 11, no operation
     1111 0001 1          cycle 4: shift   -> product 1111 0001 = -15

run() only reads the input and checks its syntax
"""

from __future__ import annotations

from .common import MAX_BITS, MIN_BITS, EngineError, Trace, parse_bits, parse_operand, success  # noqa: F401


def run(payload: dict) -> dict:
    """Website input: {"multiplicand": "5", "multiplier": "-3", "format": "decimal", "bits": "4"}."""
    bits = parse_bits(payload.get("bits", ""))
    fmt = payload.get("format", "decimal")
    multiplicand = parse_operand(payload.get("multiplicand", ""), fmt)
    multiplier = parse_operand(payload.get("multiplier", ""), fmt)
    return multiply(multiplicand, multiplier, fmt, bits)


def multiply(multiplicand: int | str, multiplier: int | str, fmt: str, bits: int) -> dict:
    """Return success(result, trace).

    Operands: an int when fmt == "decimal", a string of 0/1 digits when
    fmt == "binary". Raise EngineError("<friendly message>") for invalid operands.

    Operands are signed:
      * decimal operands must fit in n-bit two's complement:
        -2^(n-1) to 2^(n-1) - 1  (e.g. -8 to 7 for n = 4)
      * binary operands are read as n-bit two's complement ("1101" at 4 bits
        is -3). Shorter input is padded with 0s on the left, so "101" at
        4 bits is 0101 = +5. Input longer than n bits is an error.
      * every pair in range must give the right product, including the most
        negative multiplicand (e.g. -8 x -8 = 64 at 4 bits).

    Required result format:

        {
          "bits": <n as an int>,
          "multiplicand": {"decimal": "<signed str>", "binary": "<n-bit two's complement>"},
          "multiplier":   {"decimal": "<signed str>", "binary": "<n-bit two's complement>"},
          "product":      {"decimal": "<signed str>", "binary": "<2n-bit two's complement>"}
        }

    Required trace: Trace(columns=["A", "Q", "Q-1", "M"]) with one row per line
    of the example above: initialize, then for each cycle the add/subtract/
    no-operation row and the shift row (1 + 2n rows). Register cells are 0/1
    strings with no spaces; "Q-1" is a single "0" or "1".
    """
    if not isinstance(bits, int) or isinstance(bits, bool) or not MIN_BITS <= bits <= MAX_BITS:
        raise EngineError(f"Data size must be between {MIN_BITS} and {MAX_BITS} bits.")

    if fmt == "decimal":
        if not isinstance(multiplicand, int) or isinstance(multiplicand, bool):
            raise EngineError("Decimal operands must be whole numbers.")
        if not isinstance(multiplier, int) or isinstance(multiplier, bool):
            raise EngineError("Decimal operands must be whole numbers.")
        multiplicand_value = multiplicand
        multiplier_value = multiplier
    elif fmt == "binary":
        if not isinstance(multiplicand, str) or not multiplicand or any(bit not in "01" for bit in multiplicand):
            raise EngineError("Multiplicand must be a binary number (use only 0 and 1).")
        if not isinstance(multiplier, str) or not multiplier or any(bit not in "01" for bit in multiplier):
            raise EngineError("Multiplier must be a binary number (use only 0 and 1).")
        multiplicand_value = int(multiplicand, 2)
        multiplier_value = int(multiplier, 2)
    else:
        raise EngineError(f"Unknown input format '{fmt}'.")

    limit = 1 << bits
    if not 0 <= multiplicand_value < limit:
        raise EngineError(f"Multiplicand must be between 0 and {limit - 1} for {bits} bits.")
    if not 0 <= multiplier_value < limit:
        raise EngineError(f"Multiplier must be between 0 and {limit - 1} for {bits} bits.")

    multiplicand_binary = format(multiplicand_value, f"0{bits}b")
    multiplier_binary = format(multiplier_value, f"0{bits}b")

    carry = 0
    accumulator = 0
    quotient = multiplier_value
    trace = Trace(columns=["C", "A", "Q", "M"])
    trace.add(
        "Initialize",
        "Load the multiplicand into M and the multiplier into Q.",
        {
            "C": "0",
            "A": format(accumulator, f"0{bits}b"),
            "Q": format(quotient, f"0{bits}b"),
            "M": multiplicand_binary,
        },
        highlight=["C", "A", "Q", "M"],
    )

    for cycle in range(1, bits + 1):
        if quotient & 1:
            total = accumulator + multiplicand_value
            carry = total >> bits
            accumulator = total & (limit - 1)
            add_action = "Q0 = 1, add M to A."
            add_highlight = ["C", "A"]
        else:
            carry = 0
            add_action = "Q0 = 0, no addition."
            add_highlight = []

        trace.add(
            f"Cycle {cycle}",
            add_action,
            {
                "C": str(carry),
                "A": format(accumulator, f"0{bits}b"),
                "Q": format(quotient, f"0{bits}b"),
                "M": multiplicand_binary,
            },
            highlight=add_highlight,
        )

        combined = (carry << (2 * bits)) | (accumulator << bits) | quotient
        combined >>= 1
        carry = combined >> (2 * bits)
        accumulator = (combined >> bits) & (limit - 1)
        quotient = combined & (limit - 1)
        trace.add(
            f"Cycle {cycle}",
            "Shift C:A:Q right by one bit.",
            {
                "C": str(carry),
                "A": format(accumulator, f"0{bits}b"),
                "Q": format(quotient, f"0{bits}b"),
                "M": multiplicand_binary,
            },
            highlight=["C", "A", "Q"],
        )

    product = (accumulator << bits) | quotient
    result = {
        "bits": bits,
        "multiplicand": {
            "decimal": str(multiplicand_value),
            "binary": multiplicand_binary,
        },
        "multiplier": {
            "decimal": str(multiplier_value),
            "binary": multiplier_binary,
        },
        "product": {
            "decimal": str(product),
            "binary": format(product, f"0{2 * bits}b"),
        },
    }
    return success(result, trace)
