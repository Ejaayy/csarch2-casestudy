// Cabinet 02 screen. The math lives in engine/multiplication.py.
import { useState, type FormEvent } from "react";
import type { OperandFormat } from "../python/types";
import { EngineStatus, ErrorMessage, Field, FormatPicker, NumberRow } from "./shared";
import { TraceViewer } from "./TraceViewer";
import { useSimulation } from "./useSimulation";

export function MultiplicationSim() {
  const sim = useSimulation("multiply");
  const [multiplicand, setMultiplicand] = useState("13");
  const [multiplier, setMultiplier] = useState("11");
  const [format, setFormat] = useState<OperandFormat>("decimal");
  const [bits, setBits] = useState("4");

  function submit(event: FormEvent) {
    event.preventDefault();
    sim.run({ multiplicand, multiplier, format, bits });
  }

  const result = sim.response?.ok ? sim.response.result : null;
  return (
    <div className="sim">
      <EngineStatus state={sim.engine} />
      <form className="sim-form" onSubmit={submit}>
        <FormatPicker value={format} onChange={setFormat} />
        <Field label="Multiplicand (M)">
          <input value={multiplicand} onChange={(e) => setMultiplicand(e.target.value)} />
        </Field>
        <Field label="Multiplier (Q)">
          <input value={multiplier} onChange={(e) => setMultiplier(e.target.value)} />
        </Field>
        <Field label="Data size (bits)">
          <input value={bits} onChange={(e) => setBits(e.target.value)} inputMode="numeric" />
        </Field>
        <button className="run" disabled={sim.engine !== "ready" || sim.busy}>
          Multiply
        </button>
      </form>

      <ErrorMessage error={sim.response?.error} />
      {result && (
        <dl className="summary">
          <NumberRow label="Multiplicand" value={result.multiplicand} />
          <NumberRow label="Multiplier" value={result.multiplier} />
          <NumberRow label="Product (A:Q)" value={result.product} strong />
        </dl>
      )}
      {sim.response?.ok && <TraceViewer columns={sim.response.columns} steps={sim.response.steps} />}
    </div>
  );
}
