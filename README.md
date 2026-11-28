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

```
 browser form ──JSON──▶ src/python/bridge.ts ──▶ engine/api.py dispatch()
                                                     │
                       conversion.py / multiplication.py / division.py
                                                     │
 screen (result + TraceViewer) ◀──JSON── {"ok", "error", "result", "columns", "steps"}
```

1. A cabinet screen (`src/simulators/*Sim.tsx`) calls `runEngine("multiply", {...})`.
2. `bridge.ts` loads Pyodide (CPython compiled to WebAssembly) once, copies `engine/*.py` into its virtual disk and calls `engine.api.dispatch(name, json_string)`.
3. Python validates input and returns one JSON string. Operands, binary registers and decimal results cross the bridge as strings to preserve precision and leading zeros. Result metadata such as the bit width can be numeric.
4. The screen shows `result`, and `TraceViewer` plays back `steps` with Reset, Prev, Play/Pause, Next and Show all.

Run the same code from a terminal (Python 3.12+ recommended; Pyodide runs 3.13):

```sh
python -m engine convert value=-5 bits=8
python -m engine multiply multiplicand=13 multiplier=11 format=decimal bits=4
python -m engine divide dividend=1011 divisor=11 format=binary bits=4
python -m unittest -v            # all tests
python -m unittest tests.test_division -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for who owns what and how to add an algorithm.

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
