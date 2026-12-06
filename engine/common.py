"""Shared plumbing used by every cabinet.

This file deliberately contains NO course logic: no binary conversion, no
range formulas, no two's complement. Those belong to the cabinet owners.
It only provides:

  * EngineError  - how to report bad input to the website
  * input syntax checks (is this text a whole number? only 0s and 1s?)
  * Trace        - how to record the step-by-step solution for the screen
  * success() / failure() - the response format the website expects

Big numbers: JavaScript numbers lose precision above 2**53, so every number
sent back to the website must be a *string*. Never put a raw int in a result.
"""

from __future__ import annotations

import re

# Data-size limits shared by all three cabinets (spec: "2 bits to 64 bits and beyond").
# 1024 is an arbitrary UI-friendly ceiling. Change it in one place.
MIN_BITS = 2
MAX_BITS = 1024


class EngineError(ValueError):
    """A problem with the user's input.

    Raise this with a friendly message whenever an input is invalid
    (out of range, division by zero, ...). api.call() turns it into
    {"ok": false, "error": "<message>"} and the website shows the message.
    Any *other* exception is treated as a bug and shown as "Internal error".
    """


# --------------------------------------------------------------------------- #
# Input syntax checks (text -> cleaned value). No range checking here.
# --------------------------------------------------------------------------- #

_DECIMAL = re.compile(r"^[+-]?\d+$")
_BINARY = re.compile(r"^[01]+$")


def parse_bits(raw: object) -> int:
    """Validate the data size typed by the user (a whole number of bits)."""
    text = str(raw).strip()
    if not text.isdigit():
        raise EngineError("Data size must be a whole number of bits.")
    bits = int(text)
    if not MIN_BITS <= bits <= MAX_BITS:
        raise EngineError(f"Data size must be between {MIN_BITS} and {MAX_BITS} bits.")
    return bits


def parse_decimal(raw: object) -> int:
    """'+12', '-7', '0042' -> int. Rejects fractions, blanks and letters."""
    text = str(raw).strip().replace(",", "").replace("_", "")
    if not _DECIMAL.match(text):
        raise EngineError(f"'{raw}' is not a whole decimal number.")
    return int(text)


def parse_binary(raw: object) -> str:
    """Clean a binary string typed by the user: '0b1010 0001' -> '10100001'.

    Returns the digits as a STRING. Deciding what they mean (unsigned or
    signed, how to pad them, whether they fit) is the cabinet's job.
    """
    text = str(raw).strip().replace(" ", "").replace("_", "")
    if text[:2].lower() == "0b":
        text = text[2:]
    if not _BINARY.match(text):
        raise EngineError(f"'{raw}' is not a binary number (use only 0 and 1).")
    return text


def parse_operand(raw: object, fmt: str) -> int | str:
    """Syntax-check one operand.

    fmt "decimal" -> returns an int
    fmt "binary"  -> returns a string of 0/1 digits
    """
    if fmt == "decimal":
        return parse_decimal(raw)
    if fmt == "binary":
        return parse_binary(raw)
    raise EngineError(f"Unknown input format '{fmt}'.")


# --------------------------------------------------------------------------- #
# Step-by-step traces and responses
# --------------------------------------------------------------------------- #


class Trace:
    """Collects the step-by-step solution the website plays back.

        trace = Trace(columns=["A", "Q", "Q-1", "M"])
        trace.add("Initialize", "description of what happened", {"A": "0000", "Q": "1101", ...})
        trace.add("Cycle 1", "...", {...}, highlight=["A"])
        return success(result, trace)

    columns    order of register columns in the on-screen table
    registers  {column name: text to show}; omit a column to leave the cell blank
    highlight  columns that changed in this step (drawn brighter on screen)
    note       optional longer explanation shown under the action
    """

    def __init__(self, columns: list[str]):
        self.columns = list(columns)
        self.steps: list[dict] = []

    def add(
        self,
        title: str,
        action: str,
        registers: dict[str, str] | None = None,
        *,
        highlight: list[str] | None = None,
        note: str | None = None,
    ) -> None:
        self.steps.append(
            {
                "title": title,
                "action": action,
                "registers": dict(registers or {}),
                "highlight": list(highlight or []),
                "note": note,
            }
        )


def success(result: dict, trace: Trace | None = None) -> dict:
    """The response an algorithm returns when it worked."""
    return {
        "ok": True,
        "error": None,
        "result": result,
        "columns": trace.columns if trace else [],
        "steps": trace.steps if trace else [],
    }


def failure(message: str, debug: str | None = None) -> dict:
    """The response shown when something went wrong (built by api.call)."""
    return {"ok": False, "error": message, "debug": debug, "result": None, "columns": [], "steps": []}
