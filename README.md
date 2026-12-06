# Binary Arcade

An interactive pixel-art arcade for De La Salle University's CSARCH2 Machine 1 project. Each cabinet opens a browser-based Python simulator. The current engine validates input and reports the three pending algorithm implementations.

![Desktop arcade room](docs/screenshots/arcade-desktop.png)

## Local development

Use Node.js 22.12 or newer and npm.

```sh
npm ci
npm run dev
```

Open the local URL printed by Vite. Run `npm run build` to type-check the TypeScript source and produce `dist/`. Use `npm run preview` to serve that build. All production artwork, fonts and audio run locally in the browser.

## Python engine

### Frontend and Computational Engine Integration

```
 browser form ──JSON──▶ src/python/bridge.ts ──▶ engine/api.py dispatch()
                                                     │
                       conversion.py / multiplication.py / division.py
                                                     │
 screen (result + TraceViewer) ◀──JSON── {"ok", "error", "result", "columns", "steps"}
```

The React/TypeScript cabinet screens submit inputs through `src/simulators/useSimulation.ts`, which calls `runEngine()` in `src/python/bridge.ts`. The bridge loads Pyodide (CPython compiled to WebAssembly) once, mounts Vite-bundled Python sources in its virtual filesystem, and passes JSON inputs to `dispatch()` in `engine/api.py`. The dispatcher selects the corresponding `run()` function in `engine/conversion.py`, `engine/multiplication.py`, or `engine/division.py` for validation and computation. Calculations run entirely in the browser; only static assets and the Pyodide runtime are downloaded, with no separate backend server.

`engine/common.py` provides `Trace`, `success()`, and `failure()` to package results, errors, register columns, and execution steps. The dispatcher returns a JSON string, which the bridge parses into the response described by `src/python/types.ts`; operands, binary registers, and decimal results remain strings to preserve precision and leading zeros. The hook stores this response, the cabinet screens render results inside `src/simulators/SimulationConsole.tsx`, and the console passes `columns` and `steps` to `src/simulators/TraceViewer.tsx` for playback and a step-by-step table with highlighted register changes.

Run the same code from a terminal (Python 3.12+ recommended; Pyodide runs 3.13):

```sh
python -m engine convert value=-5 bits=8
python -m engine multiply multiplicand=5 multiplier=-3 format=decimal bits=4
python -m engine divide dividend=1011 divisor=11 format=binary bits=4
python -m unittest -v            # all tests
python -m unittest tests.test_division -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for who owns what and how to add an algorithm.

## Test cases

Screenshots are in `docs/test-cases/`. Each case links the result screen and, where there is one, the execution trace. Expected values were checked against `python -m engine`.

### Integer conversion (Cabinet 01)

Each input is shown as unsigned binary and as signed two's complement.

| # | Case | Input | Expected | Screenshots |
|---|---|---|---|---|
| 1 | Positive | 5, 8 bits | unsigned `00000101`, signed `00000101` | [result](docs/test-cases/conversion/5_8bits.png) · [trace](docs/test-cases/conversion/5_8bits_trace.png) |
| 2 | Negative | -5, 8 bits | unsigned out of range, signed `11111011` | [result](docs/test-cases/conversion/-5_8bits.png) · [trace](docs/test-cases/conversion/-5_8bits_trace.png) |
| 3 | Zero | 0, 8 bits | unsigned `00000000`, signed `00000000` | [result](docs/test-cases/conversion/0_8bits.png) · [trace](docs/test-cases/conversion/0_8bits_trace.png) |
| 4 | Unsigned max | 255, 8 bits | unsigned `11111111`, signed out of range (-128 to 127) | [result](docs/test-cases/conversion/255_8bits.png) · [trace](docs/test-cases/conversion/255_8bits_trace.png) |
| 5 | Signed min | -128, 8 bits | unsigned out of range, signed `10000000` | [result](docs/test-cases/conversion/-128_8bits.png) · [trace](docs/test-cases/conversion/-128_8bits_trace.png) |
| 6 | Smallest size, unsigned max | 3, 2 bits | unsigned `11`, signed out of range (-2 to 1) | [result](docs/test-cases/conversion/3_2bits.png) · [trace](docs/test-cases/conversion/3_2bits_trace.png) |
| 7 | Smallest size, signed min | -2, 2 bits | unsigned out of range, signed `10` | [result](docs/test-cases/conversion/-2_2bits.png) · [trace](docs/test-cases/conversion/-2_2bits_trace.png) |
| 8 | 64-bit unsigned max | 18446744073709551615, 64 bits | unsigned: 64 ones, signed out of range | [result](docs/test-cases/conversion/18446744073709551615_64bits.png) · [trace](docs/test-cases/conversion/18446744073709551615_64bits_trace.png) |
| 9 | 64-bit signed min | -9223372036854775808, 64 bits | unsigned out of range, signed: `1` then 63 zeros | [result](docs/test-cases/conversion/-9223372036854775808_64bits.png) · [trace](docs/test-cases/conversion/-9223372036854775808_64bits_trace.png) |
| 10 | Beyond 64 bits | -1, 128 bits | unsigned out of range, signed: 128 ones | [result](docs/test-cases/conversion/-1_128bits.png) · [trace](docs/test-cases/conversion/-1_128bits_trace.png) |
| 11 | Too large for both | 367, 8 bits | out of range for unsigned and signed | [result](docs/test-cases/conversion/367_8bits.png) |
| 12 | Too small for both | -367, 8 bits | out of range for unsigned and signed | [result](docs/test-cases/conversion/-367_8bits.png) |
| 13 | Not a whole number | 1.5, 128 bits | "'1.5' is not a whole decimal number." | [result](docs/test-cases/conversion/1.5_128bits.png) |
| 14 | Data size too small | 1, 1 bit | "Data size must be between 2 and 1024 bits." | [result](docs/test-cases/conversion/1_1bits.png) |

### Sequential circuit binary multiplier (Cabinet 02)

Operands are signed. The product is 2n bits and the trace has 1 + 2n steps.

| # | Case | Input | Expected | Screenshots |
|---|---|---|---|---|
| 1 | Positive × negative | 5 × -3, 4 bits | -15, `11110001` | [result](docs/test-cases/multiplication/5-neg3-bits4.png) · [trace](docs/test-cases/multiplication/5-neg3-bits4-trace.png) |
| 2 | Both positive | 6 × 5, 4 bits | 30, `00011110` | [result](docs/test-cases/multiplication/6-5-bits4.png) · [trace](docs/test-cases/multiplication/6-5-bits4-trace.png) |
| 3 | Both negative | -5 × -3, 4 bits | 15, `00001111` | [result](docs/test-cases/multiplication/neg5-neg3-bits4.png) · [trace](docs/test-cases/multiplication/neg5-neg3-bits4-trace.png) |
| 4 | Zero operand | 0 × -7, 4 bits | 0, `00000000` | [result](docs/test-cases/multiplication/0-neg7-bits4.png) · [trace](docs/test-cases/multiplication/0-neg7-bits4-trace.png) |
| 5 | Largest positive | 7 × 7, 4 bits | 49, `00110001` | [result](docs/test-cases/multiplication/7-7-bits4.png) · [trace](docs/test-cases/multiplication/7-7-bits4-trace.png) |
| 6 | Most negative multiplier | 7 × -8, 4 bits | -56, `11001000` | [result](docs/test-cases/multiplication/7-neg8-bits4.png) · [trace](docs/test-cases/multiplication/7-neg8-bits4-trace.png) |
| 7 | Negative × positive | -7 × 7, 4 bits | -49, `11001111` | [result](docs/test-cases/multiplication/neg7-7-bits4.png) · [trace](docs/test-cases/multiplication/neg7-7-bits4-trace.png) |
| 8 | Both negative, most negative multiplier | -7 × -8, 4 bits | 56, `00111000` | [result](docs/test-cases/multiplication/neg7-neg8-bits4.png) · [trace](docs/test-cases/multiplication/neg7-neg8-bits4-trace.png) |
| 9 | Smallest size | -1 × -1, 2 bits | 1, `0001` | [result](docs/test-cases/multiplication/neg1-neg1-bits2.png) · [trace](docs/test-cases/multiplication/neg1-neg1-bits2-trace.png) |
| 10 | 8-bit | 100 × -75, 8 bits | -7500, `1110001010110100` | [result](docs/test-cases/multiplication/100-neg75-bits8.png) · [trace](docs/test-cases/multiplication/100-neg75-bits8-trace.png) |
| 11 | Binary input | `0101` × `0011`, 4 bits | 15, `00001111` | [result](docs/test-cases/multiplication/bin5-bin3-bits4.png) · [trace](docs/test-cases/multiplication/bin5-bin3-bits4-trace.png) |
| 12 | 64-bit extremes | 9223372036854775807 × -9223372036854775808, 64 bits | -85070591730234615856620279821087277056 | [result](docs/test-cases/multiplication/9223372036854775807-neg9223372036854775808-bits64.png) · [trace](docs/test-cases/multiplication/9223372036854775807-neg9223372036854775808-bits64-trace.png) |
| 13 | Beyond 64 bits | -1 × -1, 128 bits | 1 | [result](docs/test-cases/multiplication/neg1-neg1-bits128.png) · [trace](docs/test-cases/multiplication/neg1-neg1-bits128-trace.png) |
| 14 | Out of range | 8 × 1, 4 bits | "Multiplicand must be between -8 and 7 for 4 bits." | [result](docs/test-cases/multiplication/8-1-out-of-range.png) |
| 15 | Binary too long | `10101` × `1`, 4 bits | "Multiplicand is longer than 4 bits." | [result](docs/test-cases/multiplication/10101-1-bin-too-long.png) |
| 16 | Not binary | `1231a`, binary, 4 bits | "'1231a' is not a binary number (use only 0 and 1)." | [result](docs/test-cases/multiplication/bad-input.png) |

### Non-restoring division (Cabinet 03)

Operands are unsigned. A and M are n + 1 bits, so A:Q is 2n + 1 bits. The trace has 1 + 2n steps, plus one if the final correction runs.

| # | Case | Input | Expected | Screenshots |
|---|---|---|---|---|
| 1 | Basic | 11 ÷ 3, 4 bits | Q `0011` (3), R `00010` (2), no correction | [result](docs/test-cases/division/11-3_4bits.png) · [trace](docs/test-cases/division/11-3_4bits_trace.png) |
| 2 | Binary input | `1011` ÷ `11`, 4 bits | Q `0011` (3), R `00010` (2), no correction | [result](docs/test-cases/division/bin-11-3_4bits.png) · [trace](docs/test-cases/division/bin-11-3_4bits_trace.png) |
| 3 | Correction runs | 11 ÷ 4, 4 bits | Q `0010` (2), R `00011` (3), corrected | [result](docs/test-cases/division/11-4_4bits.png) · [trace](docs/test-cases/division/11-4_4bits_trace.png) |
| 4 | Dividend < divisor | 3 ÷ 4, 4 bits | Q `0000` (0), R `00011` (3), corrected | [result](docs/test-cases/division/3-4_4bits.png) · [trace](docs/test-cases/division/3-4_4bits_trace.png) |
| 5 | Small values | 3 ÷ 2, 4 bits | Q `0001` (1), R `00001` (1), no correction | [result](docs/test-cases/division/3-2_4bits.png) · [trace](docs/test-cases/division/3-2_4bits_trace.png) |
| 6 | Equal operands | 7 ÷ 7, 4 bits | Q `0001` (1), R `00000` (0), no correction | [result](docs/test-cases/division/7-7_4bits.png) · [trace](docs/test-cases/division/7-7_4bits_trace.png) |
| 7 | Divide by 1 | 15 ÷ 1, 4 bits | Q `1111` (15), R `00000` (0), no correction | [result](docs/test-cases/division/15-1_4bits.png) · [trace](docs/test-cases/division/15-1_4bits_trace.png) |
| 8 | Zero dividend | 0 ÷ 5, 4 bits | Q `0000` (0), R `00000` (0), corrected | [result](docs/test-cases/division/0-5_4bits.png) · [trace](docs/test-cases/division/0-5_4bits_trace.png) |
| 9 | 64-bit | 18446744073709551615 ÷ 7, 64 bits | Q 2635249153387078802, R 1 | [result](docs/test-cases/division/18446744073709551615-7-64bits.png) · [trace](docs/test-cases/division/18446744073709551615-7-64bits_trace.png) |
| 10 | Division by zero | 9 ÷ 0, 64 bits | "Division by zero" | [result](docs/test-cases/division/division-by-zero.png) |
| 11 | Out of range | 16 ÷ 1, 4 bits | "Both operands must fit in 4 unsigned bits." | [result](docs/test-cases/division/out-of-range.png) |
| 12 | Negative operand | -4 ÷ 2, 4 bits | "Negative value" | [result](docs/test-cases/division/negative-value.png) |
| 13 | Not a number | 12a ÷ 1, 4 bits | "'12a' is not a whole decimal number." | [result](docs/test-cases/division/invalid_input.png) |

## Controls

Click or tap a cabinet to enter. Tab focuses cabinet links, Left and Right move between them, and Enter opens the focused station. On portrait phones and tablets, the controls below the room move between stations. The return link and browser Back restore cabinet focus. Sound starts muted. The header offers ambient sound and fullscreen where supported. Reduced-motion preferences disable CRT sweeps, camera pans and entry zooms.

## Architecture

- **Room and routing** — `src/main.tsx` composes the artwork, cabinet controls, status strip and station view. Hash routes support direct links, reloads and browser history on static hosts.
- **Cabinet registry** — `src/cabinets.ts` binds each station's ID, course functionality label, route, accent, artwork, scene bounds, CRT bounds and description. The registry also defines each marquee, diagnostic mode and start lamp. Hotspot coordinates are relative to each cabinet. Edit this registry to change a cabinet.
- **Interactive surfaces** — `src/components/ArcadeCabinet.tsx` uses native links over the room, independent artwork layers and clipped CRT overlays. CSS controls focus, lighting and selection feedback.
- **Station interface** — `src/components/Station.tsx` receives a typed cabinet descriptor and mounts the matching simulator screen from `src/simulators/` (see `src/simulators/index.ts`).
- **Python engine** — every calculation lives in `engine/` as plain Python (standard library only). The browser runs it with [Pyodide](https://pyodide.org), so the site stays static with no server. See [Python engine](#python-engine) below.
- **Audio** — `src/components/AudioControl.tsx` synthesizes a low electrical hum with the Web Audio API after a user gesture. Muting closes the audio context.
- **Design tokens and motion** — `src/style.css` contains the palette, type, HUD, responsive camera framing, transitions and reduced-motion rules. The project uses plain CSS for the scene's custom geometry and animations.

## Artistic direction

The room faces the player squarely, borrowing the reference's dark brick, recessed monitors, illuminated control decks and color reflected in the floor. Cyan, violet and rose identify the three physical stations. A compact wall sign leaves the three CRTs as the brightest functional surfaces. Their attract-mode examples show word encoding, a multiplier register bus and accumulator timing traces. Course labels sit inside the physical marquee lightboxes.

The environment uses one master composition to keep the machines, brick courses and floor reflections registered. Masked cabinet sprites scale from their feet when highlighted. The marquee, CRT face and start lamp travel with each sprite. The active station carries an illuminated start strip, a faster lamp pulse and a matching three-position HUD indicator. HTML handles navigation and marquee lettering. The SVG readouts in `src/components/DiagnosticDisplay.tsx` use fixed sample data. Replacement cabinet art should fit its existing footprint. Moving machines to new positions also requires updating the underlying room plate and floor reflections.

[Artwork manifest and generation brief](docs/artwork.md) · [Portrait screenshot](docs/screenshots/arcade-mobile.png)

## Deployment

The static deployment target is Vercel. The checked-in configuration selects Vite, runs `npm run build` and serves `dist/`. Vite embeds the Python source modules in the application bundle. On first cabinet entry the browser downloads Pyodide 0.28.3 from jsDelivr and mounts the bundled modules into its virtual filesystem.

1. Commit the reviewed Role 01 changes on the feature branch. Open a pull request and follow the repository's review process.
2. In Vercel, choose **Add New → Project**, import the GitHub repository and select its root directory. Use Node.js 22.12 or later and the checked-in build settings. Deploy the reviewed revision.
3. Open the deployment URL in a fresh browser session. Enter each cabinet, wait for **Python ready** and submit an invalid operand to verify Python dispatch. Refresh each of `/#/integer-conversion`, `/#/binary-multiplication` and `/#/binary-division`.
4. Set the verified production URL as the GitHub repository's **About → Website**. After the cabinet owners deliver the algorithms, run the acceptance suite again and verify the numeric results on that URL before academic submission.

[Role 01 integration notes and development screenshots](docs/role-01-integration.md) · [Vercel's Vite deployment guide](https://vercel.com/docs/frameworks/frontend/vite)
