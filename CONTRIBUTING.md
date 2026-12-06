# Contributing

| Role | Python (the math) | Screen (the UI) | Done when |
| --- | --- | --- | --- |
| Cabinet 01 · Integer conversion (Magbitang) | `engine/conversion.py` → `convert()` | `src/simulators/ConversionSim.tsx` | `python -m unittest tests.test_conversion` passes |
| Cabinet 02 · Multiplication (Tan) | `engine/multiplication.py` → `multiply()` | `src/simulators/MultiplicationSim.tsx` | `python -m unittest tests.test_multiplication` passes |
| Cabinet 03 · Division (Aquino) | `engine/division.py` → `divide()` | `src/simulators/DivisionSim.tsx` | `python -m unittest tests.test_division` passes |
| Design & integration (Paingan) | — | `src/style.css`, `src/simulators/simulators.css`, `src/components/` | Site deployed, all three screens styled |
| QA, docs & video (Dolot) | adds cases to `tests/` | screenshots in `docs/screenshots/` | README analysis, video link and deployment link in place |

Shared plumbing: `engine/common.py` (input syntax checks, `EngineError`, `Trace`, `success`), `engine/api.py`, `src/python/bridge.ts`, `src/simulators/TraceViewer.tsx`. It contains no conversion or arithmetic logic. Change it only after telling the team; every cabinet depends on it.

## Writing an algorithm

1. Read the docstring of your module. It lists the requirements, a hand-solved example, and the exact result format the website and tests expect.
2. `run()` only checks input syntax: whole numbers, 0/1 digits, data size from 2 to 1024. Range checks, decimal-to-binary conversion, division by zero and the algorithm itself are yours. Report invalid input with `raise EngineError("friendly message")`.
3. Record every step with `Trace.add(title, action, registers, highlight=[...])`. The website shows steps in the order you add them.
4. Return `success(result, trace)`. Every number in `result` is a string (except `bits`), because JavaScript cannot hold very large integers exactly.
5. Check progress with `python -m engine ...` in a terminal, then with `npm run dev` in the browser. Python edits reload on refresh.

Python runs in the browser, so use the standard library only: no `pip install` packages.

## Workflow

```sh
git checkout -b cabinet-02-multiplication
# ...work...
python -m unittest -v
npm run build              # type-check and build the site
git push -u origin cabinet-02-multiplication   # then open a pull request into main
```

Open one pull request per task. Someone other than the author reviews it before merging. Do not push directly to `main`.
