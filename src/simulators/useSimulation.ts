import { useEffect, useRef, useState } from "react";
import { loadEngine, runEngine } from "../python/bridge";
import type { EngineResponse, Operations } from "../python/types";

export type EngineState = "loading" | "ready" | "failed";

export function useSimulation<K extends keyof Operations>(name: K) {
  const [engine, setEngine] = useState<EngineState>("loading");
  const [response, setResponse] =
    useState<EngineResponse<Operations[K]["result"]>>();
  const [runtimeError, setRuntimeError] = useState<string>();
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const mounted = useRef(false);

  useEffect(() => {
    mounted.current = true;
    loadEngine().then(
      () => mounted.current && setEngine("ready"),
      () => mounted.current && setEngine("failed"),
    );
    return () => {
      mounted.current = false;
    };
  }, []);

  async function run(input: Operations[K]["input"]) {
    if (pending.current || engine !== "ready") return;
    pending.current = true;
    setBusy(true);
    setResponse(undefined);
    setRuntimeError(undefined);
    try {
      // Give the cabinet a paint before synchronous CPython dispatch.
      await new Promise<void>((done) => window.setTimeout(done, 32));
      if (!mounted.current) return;
      const next = await runEngine(name, input);
      if (mounted.current) setResponse(next);
    } catch (error) {
      console.error(error);
      if (mounted.current)
        setRuntimeError(
          "The Python request failed. Run the calculation again.",
        );
    } finally {
      pending.current = false;
      if (mounted.current) setBusy(false);
    }
  }

  return { engine, response, runtimeError, busy, run };
}
