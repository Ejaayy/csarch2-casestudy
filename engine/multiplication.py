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

from .common import MAX_BITS, MIN_BITS, EngineError, Trace, parse_bits, parse_operand, success  # noqa: F401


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
