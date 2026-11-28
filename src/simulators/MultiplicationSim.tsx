// Cabinet 02 screen. The math lives in engine/multiplication.py.
import { useState, type FormEvent } from "react";
import type { OperandFormat } from "../python/types";
import { Field, FormatPicker, NumberRow } from "./shared";
import { SimulationConsole } from "./SimulationConsole";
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
    <SimulationConsole
      sim={sim}
      command="Multiply"
      onSubmit={submit}
      controls={
        <>
          <FormatPicker value={format} onChange={setFormat} />
          <Field label="Multiplicand (M)">
            <input
              value={multiplicand}
              onChange={(e) => setMultiplicand(e.target.value)}
            />
          </Field>
          <Field label="Multiplier (Q)">
            <input
              value={multiplier}
              onChange={(e) => setMultiplier(e.target.value)}
            />
          </Field>
          <Field label="Data size (bits)">
            <input
              value={bits}
              onChange={(e) => setBits(e.target.value)}
              inputMode="numeric"
            />
          </Field>
        </>
      }
    >
      {result && (
        <dl className="summary">
          <NumberRow label="Multiplicand" value={result.multiplicand} />
          <NumberRow label="Multiplier" value={result.multiplier} />
          <NumberRow label="Product (A:Q)" value={result.product} strong />
        </dl>
      )}
    </SimulationConsole>
  );
}
