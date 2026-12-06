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
    # Unsigned range: [0, 2^bits - 1]
    u_min = 0
    u_max = (1 << bits) - 1
    u_ok = u_min <= value <= u_max
    u_error = None if u_ok else f"{value} is outside unsigned {bits}-bit range ({u_min} to {u_max})."
    u_bin = None

    # Signed two's complement range: [-2^(bits-1), 2^(bits-1) - 1]
    s_min = -(1 << (bits - 1))
    s_max = (1 << (bits - 1)) - 1
    s_ok = s_min <= value <= s_max
    s_error = None if s_ok else f"{value} is outside signed {bits}-bit range ({s_min} to {s_max})."
    s_bin = None

    trace = Trace(columns=["Quotient", "Remainder", "Binary"])
    trace.add(
        "Range check",
        f"Check {value} against {bits}-bit unsigned and signed limits",
        note=(
            f"Unsigned: [{u_min}, {u_max}] ({'OK' if u_ok else 'out of range'}) | "
            f"Signed: [{s_min}, {s_max}] ({'OK' if s_ok else 'out of range'})"
        ),
    )

    # Only trace bit construction if at least one representation fits
    if u_ok or s_ok:
        magnitude = abs(value)
        if magnitude == 0:
            raw_bin = "0"
            trace.add(
                "Divide by 2",
                "0 ÷ 2 = 0, remainder 0",
                {"Quotient": "0", "Remainder": "0", "Binary": "0"},
                highlight=["Remainder", "Binary"],
            )
        else:
            q = magnitude
            digits: list[str] = []
            step_num = 1
            while q > 0:
                prev_q = q
                q, rem = divmod(q, 2)
                digits.append(str(rem))
                partial = "".join(reversed(digits))
                trace.add(
                    f"Div {step_num}",
                    f"{prev_q} ÷ 2 = {q}, remainder {rem}",
                    {"Quotient": str(q), "Remainder": str(rem), "Binary": partial},
                    highlight=["Remainder", "Binary"],
                )
                step_num += 1
            raw_bin = "".join(reversed(digits))

        padded_mag = raw_bin.zfill(bits)
        trace.add(
            "Zero-pad",
            f"Pad |{value}| to {bits} bits",
            {"Binary": padded_mag},
            highlight=["Binary"],
        )

        if u_ok:
            u_bin = padded_mag
            trace.add(
                "Unsigned",
                f"Unsigned {bits}-bit representation of {value}",
                {"Binary": u_bin},
                highlight=["Binary"],
            )
        else:
            trace.add("Unsigned", u_error)

        if s_ok:
            if value >= 0:
                s_bin = padded_mag
                trace.add(
                    "Signed",
                    "Non-negative value: signed matches unsigned",
                    {"Binary": s_bin},
                    highlight=["Binary"],
                )
            else:
                ones_comp = "".join("1" if b == "0" else "0" for b in padded_mag)
                trace.add(
                    "1's complement",
                    "Invert all bits of padded magnitude",
                    {"Binary": ones_comp},
                    highlight=["Binary"],
                )

                # add 1: going right to left, 1s become 0s until the first 0 becomes 1
                result_bits = list(ones_comp)
                i = bits - 1
                while result_bits[i] == "1":
                    result_bits[i] = "0"
                    i -= 1
                result_bits[i] = "1"
                s_bin = "".join(result_bits)

                trace.add(
                    "2's complement",
                    "Add 1 to get final signed representation",
                    {"Binary": s_bin},
                    highlight=["Binary"],
                )
        else:
            trace.add("Signed", s_error)

    unsigned = {
        "ok": u_ok,
        "binary": u_bin,
        "min": str(u_min),
        "max": str(u_max),
        "error": u_error,
    }
    signed = {
        "ok": s_ok,
        "binary": s_bin,
        "min": str(s_min),
        "max": str(s_max),
        "error": s_error,
    }

    result = {
        "value": str(value),
        "bits": bits,
        "unsigned": unsigned,
        "signed": signed,
    }
    return success(result, trace)
