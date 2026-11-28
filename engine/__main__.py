"""Run the engine from a terminal, exactly as the website would.

    python -m engine convert value=-5 bits=8
    python -m engine multiply multiplicand=13 multiplier=11 format=decimal bits=4
    python -m engine divide dividend=1011 divisor=0011 format=binary bits=4

Prints the same JSON the browser receives, plus a readable step table.
"""

from __future__ import annotations

import json
import sys

from .api import OPERATIONS, call


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in OPERATIONS:
        print(__doc__)
        print("Operations:", ", ".join(OPERATIONS))
        return 1
    payload = dict(arg.split("=", 1) for arg in argv[1:])
    response = call(argv[0], payload)
    print(json.dumps(response, indent=2))

    if response["steps"]:
        columns = response["columns"]
        print("\n" + " | ".join(["Step".ljust(14), *columns, "Action"]))
        for step in response["steps"]:
            cells = [step["registers"].get(c, "") for c in columns]
            print(" | ".join([step["title"].ljust(14), *cells, step["action"]]))
    return 0 if response["ok"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
