import { useEffect, useState } from "react";
import { loadEngine, runEngine } from "../python/bridge";
import type { EngineResponse, Operations } from "../python/types";

export type EngineState = "loading" | "ready" | "failed";

/**
 * Everything a cabinet screen needs to talk to Python:
 *   const sim = useSimulation("multiply");
 *   sim.run({ multiplicand: "13", ... })   // calls engine/api.py
 *   sim.response                           // what Python returned (or undefined)
 */
export function useSimulation<K extends keyof Operations>(name: K) {
  const [engine, setEngine] = useState<EngineState>("loading");
  const [response, setResponse] = useState<EngineResponse<Operations[K]["result"]>>();
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let live = true;
    loadEngine().then(
      () => live && setEngine("ready"),
      () => live && setEngine("failed"),
    );
    return () => {
      live = false;
    };
  }, []);

  async function run(input: Operations[K]["input"]) {
    setBusy(true);
    try {
      setResponse(await runEngine(name, input));
      setEngine("ready");
    } catch (error) {
      console.error(error);
      setEngine("failed");
    } finally {
      setBusy(false);
    }
  }

  return { engine, response, busy, run };
}
