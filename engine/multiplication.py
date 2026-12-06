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

    # Validate the 'bits' parameter and input operands based on the format.
    if not isinstance(bits, int) or isinstance(bits, bool) or not MIN_BITS <= bits <= MAX_BITS:
        raise EngineError(f"Data size must be between {MIN_BITS} and {MAX_BITS} bits.")

    # If input format is decimal, validate that the operands are integers and within the allowed range.
    if fmt == "decimal":
        if not isinstance(multiplicand, int) or isinstance(multiplicand, bool):
            raise EngineError("Decimal operands must be whole numbers.")
        if not isinstance(multiplier, int) or isinstance(multiplier, bool):
            raise EngineError("Decimal operands must be whole numbers.")
        multiplicand_value = multiplicand
        multiplier_value = multiplier
    # If input format is binary, validate that the operands are strings containing only 0 and 1, and within the allowed bit length.
    elif fmt == "binary":
        if not isinstance(multiplicand, str) or not multiplicand or any(bit not in "01" for bit in multiplicand):
            raise EngineError("Multiplicand must be a binary number (use only 0 and 1).")
        if not isinstance(multiplier, str) or not multiplier or any(bit not in "01" for bit in multiplier):
            raise EngineError("Multiplier must be a binary number (use only 0 and 1).")
        if len(multiplicand) > bits:
            raise EngineError(f"Multiplicand is longer than {bits} bits.")
        if len(multiplier) > bits:
            raise EngineError(f"Multiplier is longer than {bits} bits.")

        # Pad the binary strings to the specified bit length and convert to signed integer values.
        multiplicand = multiplicand.zfill(bits)
        multiplier = multiplier.zfill(bits)
        multiplicand_value = int(multiplicand, 2)
        multiplier_value = int(multiplier, 2)
        half = 1 << (bits - 1)

        # Convert the padded binary strings to signed integer values.
        if multiplicand_value >= half:
            multiplicand_value -= (1 << bits)
        if multiplier_value >= half:
            multiplier_value -= (1 << bits)
    else:
        raise EngineError(f"Unknown input format '{fmt}'.")

    # Calculate the limit for the signed integer range based on the bit width.
    limit = 1 << (bits - 1)
    if not -limit <= multiplicand_value <= limit - 1:
        raise EngineError(f"Multiplicand must be between {-limit} and {limit - 1} for {bits} bits.")
    if not -limit <= multiplier_value <= limit - 1:
        raise EngineError(f"Multiplier must be between {-limit} and {limit - 1} for {bits} bits.")

    multiplicand_binary = format(multiplicand_value & ((1 << bits) - 1), f"0{bits}b")
    multiplier_binary = format(multiplier_value & ((1 << bits) - 1), f"0{bits}b")

    mask = (1 << bits) - 1

    # A is kept as a true signed value (not wrapped to n bits). A - M or A + M can
    # overflow n bits (e.g. A - (-8) = +8 at 4 bits), and the arithmetic right shift
    # must copy the *true* sign. The n-bit pattern is only used for display.
    accumulator = 0
    quotient = multiplier_value & mask
    q_minus_1 = 0
    m_bits = multiplicand_binary

    def regs() -> dict:
        return {
            "A": format(accumulator & mask, f"0{bits}b"),
            "Q": format(quotient, f"0{bits}b"),
            "Q-1": str(q_minus_1),
            "M": m_bits,
        }

    # Initialize the trace for the multiplication process.
    trace = Trace(columns=["A", "Q", "Q-1", "M"])
    trace.add(
        "Initialize",
        "Load the multiplicand into M and the multiplier into Q.",
        regs(),
        highlight=["A", "Q", "Q-1", "M"],
    )

    # Perform the multiplication using the Booth's algorithm for signed integers.
    for cycle in range(1, bits + 1):
        pair = (quotient & 1, q_minus_1)

        # Determine the action based on the current pair of Q0 and Q-1 according to Booth's algorithm.
        if pair == (1, 0):
            accumulator -= multiplicand_value
            action, highlight = "Q0 Q-1 = 10, A - M.", ["A"]
        elif pair == (0, 1):
            accumulator += multiplicand_value
            action, highlight = "Q0 Q-1 = 01, A + M.", ["A"]
        else:
            action, highlight = f"Q0 Q-1 = {pair[0]}{pair[1]}, no operation.", []
        # Record the action taken in the trace for this cycle.
        trace.add(f"Cycle {cycle}", action, regs(), highlight=highlight)

        # Arithmetic shift right of A:Q:Q-1 (Python's >> on a signed int keeps the sign).
        # Update Q-1 with the previous least significant bit of Q before the shift.
        q_minus_1 = quotient & 1
        quotient = ((accumulator & 1) << (bits - 1)) | (quotient >> 1)
        accumulator >>= 1

        trace.add(
            f"Cycle {cycle}",
            "Shift A:Q:Q-1 right by one bit.",
            regs(),
            highlight=["A", "Q", "Q-1"],
        )

    # After n cycles A is back in n-bit signed range, so A:Q is the 2n-bit product.
    product_signed = (accumulator << bits) + quotient
    product_binary_unsigned = product_signed & ((1 << (2 * bits)) - 1)

    # result dictionary containing the final product and input operands in both decimal and binary formats.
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
            "decimal": str(product_signed),
            "binary": format(product_binary_unsigned, f"0{2 * bits}b"),
        },
    }
    return success(result, trace)