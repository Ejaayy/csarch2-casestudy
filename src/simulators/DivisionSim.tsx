// Cabinet 03 screen. The math lives in engine/division.py.
import { useState, type FormEvent } from "react";
import type { OperandFormat } from "../python/types";
import { Field, FormatPicker, NumberRow } from "./shared";
import { SimulationConsole } from "./SimulationConsole";
import { useSimulation } from "./useSimulation";

export function DivisionSim() {
  const sim = useSimulation("divide");
  const [dividend, setDividend] = useState("11");
  const [divisor, setDivisor] = useState("3");
  const [format, setFormat] = useState<OperandFormat>("decimal");
  const [bits, setBits] = useState("4");

  function submit(event: FormEvent) {
    event.preventDefault();
    sim.run({ dividend, divisor, format, bits });
  }

  const result = sim.response?.ok ? sim.response.result : null;
  return (
    <SimulationConsole
      sim={sim}
      command="Divide"
      onSubmit={submit}
      controls={
        <>
          <FormatPicker value={format} onChange={setFormat} />
          <Field label="Dividend (Q)">
            <input
              value={dividend}
              onChange={(e) => setDividend(e.target.value)}
            />
          </Field>
          <Field label="Divisor (M)">
            <input
              value={divisor}
              onChange={(e) => setDivisor(e.target.value)}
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
        <>
          <dl className="summary">
            <NumberRow label="Dividend" value={result.dividend} />
            <NumberRow label="Divisor" value={result.divisor} />
            <NumberRow label="Quotient (Q)" value={result.quotient} strong />
            <NumberRow label="Remainder (A)" value={result.remainder} strong />
          </dl>
          {result.corrected && (
            <p className="note">
              Final remainder correction applied (A was negative).
            </p>
          )}
        </>
      )}
    </SimulationConsole>
  );
}
