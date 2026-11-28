"""The single doorway between the website and Python.

The browser (src/python/bridge.ts) calls exactly one function here:

    dispatch("multiply", '{"multiplicand": "13", "multiplier": "11", "format": "decimal", "bits": "4"}')

and gets back one JSON string, which the website parses and draws. Text in,
text out: no Pyodide objects, no shared memory, nothing magic. You can call the
same function from a normal terminal (see engine/__main__.py) and get exactly
what the website would receive.
"""

from __future__ import annotations

import json
import traceback

from . import conversion, division, multiplication
from .common import EngineError, failure

# operation name used by the website -> function(payload dict) -> response dict
OPERATIONS = {
    "convert": conversion.run,
    "multiply": multiplication.run,
    "divide": division.run,
}


def call(name: str, payload: dict) -> dict:
    """Run one operation and always return a response dict (never raises)."""
    if name not in OPERATIONS:
        return failure(f"Unknown operation '{name}'.")
    try:
        return OPERATIONS[name](payload)
    except EngineError as error:  # bad input -> friendly message
        return failure(str(error))
    except NotImplementedError as error:  # stub not written yet
        return failure(f"Not implemented yet: {error}")
    except Exception as error:  # a bug in our Python code
        return failure(f"Internal error: {error}", traceback.format_exc())


def dispatch(name: str, payload_json: str) -> str:
    """Entry point used by the browser: JSON string in, JSON string out."""
    try:
        payload = json.loads(payload_json)
    except json.JSONDecodeError:
        return json.dumps(failure("The website sent malformed input."))
    return json.dumps(call(name, payload))
