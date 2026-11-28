// The bridge between the website and the Python engine.
//
// How it works (no server involved):
//   1. Pyodide is the real CPython interpreter compiled to WebAssembly. We load
//      it from a CDN the first time a cabinet opens (a few seconds, then cached).
//   2. Vite bundles every file in /engine as plain text (the ?raw import below).
//      We write those files into Pyodide's virtual disk at /home/pyodide/engine.
//   3. runEngine("multiply", {...}) turns the input into a JSON string, calls
//      engine.api.dispatch(name, json) in Python, and parses the JSON string
//      that comes back. Text in, text out.
//
// You should not need to edit this file to work on an algorithm: edit
// engine/*.py and refresh the browser.

import type { EngineResponse, Operations } from "./types";

const PYODIDE_VERSION = "0.28.3"; // runs Python 3.13
const INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const HOME = "/home/pyodide";

// { "/engine/api.py": "<file contents>", ... }  (tests/ are not shipped)
const sources = import.meta.glob("/engine/**/*.py", {
  query: "?raw",
  import: "default",
  eager: true,
}) as Record<string, string>;

interface EngineApi {
  dispatch(name: string, payload: string): string;
}
interface PyodideLike {
  FS: {
    mkdirTree(path: string): void;
    writeFile(path: string, data: string): void;
  };
  runPython(code: string): unknown;
  pyimport(name: string): EngineApi;
}

let engine: Promise<EngineApi> | undefined;

/** Start loading Python (safe to call many times; it only loads once). */
export function loadEngine() {
  engine ??= boot().catch((error) => {
    engine = undefined; // allow a retry after a network failure
    throw error;
  });
  return engine;
}

async function boot(): Promise<EngineApi> {
  const { loadPyodide } = await import(/* @vite-ignore */ `${INDEX_URL}pyodide.mjs`);
  const pyodide: PyodideLike = await loadPyodide({ indexURL: INDEX_URL });
  for (const [path, code] of Object.entries(sources)) {
    const target = HOME + path;
    pyodide.FS.mkdirTree(target.slice(0, target.lastIndexOf("/")));
    pyodide.FS.writeFile(target, code);
  }
  pyodide.runPython(`import sys\nif "${HOME}" not in sys.path: sys.path.insert(0, "${HOME}")`);
  return pyodide.pyimport("engine.api");
}

/** Run one Python operation. Never throws for bad input: check response.ok. */
export async function runEngine<K extends keyof Operations>(
  name: K,
  input: Operations[K]["input"],
): Promise<EngineResponse<Operations[K]["result"]>> {
  const api = await loadEngine();
  const response = JSON.parse(api.dispatch(name, JSON.stringify(input)));
  if (response.debug) console.error(`[engine:${name}]\n${response.debug}`);
  return response;
}
