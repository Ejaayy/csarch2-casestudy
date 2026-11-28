// Cabinet 01 screen. The math lives in engine/conversion.py; this file only
// collects input, sends it to Python and draws what comes back.
import { useState, type FormEvent } from "react";
import type { Encoding } from "../python/types";
import { EngineStatus, ErrorMessage, Field, groupBits } from "./shared";
import { TraceViewer } from "./TraceViewer";
import { useSimulation } from "./useSimulation";

export function ConversionSim() {
  const sim = useSimulation("convert");
  const [value, setValue] = useState("-5");
  const [bits, setBits] = useState("8");

  function submit(event: FormEvent) {
    event.preventDefault();
    sim.run({ value, bits });
  }

  const result = sim.response?.ok ? sim.response.result : null;
  return (
    <div className="sim">
      <EngineStatus state={sim.engine} />
      <form className="sim-form" onSubmit={submit}>
        <Field label="Decimal number">
          <input value={value} onChange={(e) => setValue(e.target.value)} inputMode="numeric" />
        </Field>
        <Field label="Data size (bits)">
          <input value={bits} onChange={(e) => setBits(e.target.value)} inputMode="numeric" />
        </Field>
        <button className="run" disabled={sim.engine !== "ready" || sim.busy}>
          Convert
        </button>
      </form>

      <ErrorMessage error={sim.response?.error} />
      {result && (
        <div className="encodings">
          <EncodingCard title="Unsigned" encoding={result.unsigned} bits={result.bits} />
          <EncodingCard title="Signed (two's complement)" encoding={result.signed} bits={result.bits} />
        </div>
      )}
      {sim.response?.ok && <TraceViewer columns={sim.response.columns} steps={sim.response.steps} />}
    </div>
  );
}

function EncodingCard({ title, encoding, bits }: { title: string; encoding: Encoding; bits: number }) {
  return (
    <article className={"encoding " + (encoding.ok ? "ok" : "bad")}>
      <h2>
        {title} · {bits}-bit
      </h2>
      {encoding.ok ? (
        <code className="bits big">{groupBits(encoding.binary ?? "")}</code>
      ) : (
        <p className="sim-error">⚠ {encoding.error}</p>
      )}
      <small>
        Range {encoding.min} to {encoding.max}
      </small>
    </article>
  );
}
