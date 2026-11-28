# Role 01 integration handoff

The approved room and its cabinet artwork lead into three themed consoles. Cabinet owners still control their form inputs and result markup in `src/simulators/*Sim.tsx`. Each screen passes its controls and result view to `SimulationConsole`, which supplies the input deck, Python status, output monitor and playback area.

## Shared changes for team review

| File | Integration behavior |
| --- | --- |
| `src/simulators/TraceViewer.tsx` | Keeps the existing `columns` and `steps` inputs. Optional `complete` distinguishes a completed response with an empty trace from standby. Register names, values, highlights, actions and notes come directly from Python. Row buttons support keyboard selection. Reset stops playback, and Show all steps reveals the complete table. |
| `src/simulators/useSimulation.ts` | Clears the preceding response on submission, prevents overlapping runs and exposes request errors separately from initialization failures. The existing operation names and payloads carry through to the bridge. |
| `src/simulators/shared.tsx` | Keeps the field, format picker and number-row components. Short register words render as bit cells. Words over 128 positions have a keyboard-expandable full value. Free-text cells and the division shift placeholder are preserved. |
| `src/simulators/SimulationConsole.tsx` | Consolidates the former engine-status and error components into the output monitor. Handles runtime boot, offline recovery, pending requests, validation, pending algorithms, success and runtime errors. |

The Python modules, bridge, response types and acceptance tests retain the template versions. Teammates can implement the documented Python result and trace contracts directly. The next integration check is to run each owner's acceptance tests, then compare the corresponding browser result and trace to the Python output.

## Verification

The Vite development server and the static production preview were both exercised. The production bundle contains all seven engine source files. Edge loaded Pyodide 0.28.3, mounted the engine, and dispatched input to each cabinet. Blocking the runtime CDN produced the offline state. Restoring access and reloading the cabinet recovered the runtime.

Browser checks covered desktop and mobile entry, keyboard focus restoration, browser Back and Forward, touch selection, reduced motion, direct hash links, refresh, favicon loading and Python syntax errors. Layout checks included 320-pixel portrait and 900 × 420 landscape viewports.

Successful numeric results depend on the cabinet owners. For UI verification, browser automation supplied an isolated Python response fixture to one development tab. It exercised string operands with leading zeros and values beyond JavaScript's safe integer range, independent encoding outcomes, all five playback controls, register highlights and notes, 1,024-bit values, a 257-row trace, empty traces, and an unexpected dispatch exception. Fixture code is excluded from the build.

### Python acceptance baseline

| Suite | Test methods | Failures including subtests | Errors |
| --- | ---: | ---: | ---: |
| Shared parsing and dispatch | 7 | 0 | 0 |
| Conversion | 3 | 20 | 1 |
| Multiplication | 4 | 12 | 0 |
| Division | 6 | 13 | 1 |

The same baseline was observed before and after frontend changes. The conversion and division errors occur when tests index the empty result returned by the pending algorithms. Independent verification of signed and unsigned encodings, the sequential product, and the non-restoring quotient and remainder is pending the three implementations.

### Development screenshots

| View | Desktop | Portrait |
| --- | --- | --- |
| Arcade | [Room](screenshots/development/room-desktop.png) | [Room](screenshots/development/room-mobile.png) |
| Cabinet 01 | [Conversion](screenshots/development/cabinet-01-desktop.png) | [Conversion](screenshots/development/cabinet-01-mobile.png) |
| Cabinet 02 | [Multiplication](screenshots/development/cabinet-02-desktop.png) | [Multiplication](screenshots/development/cabinet-02-mobile.png) |
| Cabinet 03 | [Division](screenshots/development/cabinet-03-desktop.png) | [Division](screenshots/development/cabinet-03-mobile.png) |

The validation and offline captures use the production build. The playback capture uses the labeled development fixture. [Validation](screenshots/development/validation.png) · [Runtime offline](screenshots/development/runtime-offline.png) · [Trace fixture](screenshots/development/trace-development-fixture.png)

Vercel deployment settings and the steps to publish and verify the public URL are in the [README](../README.md#deployment).
