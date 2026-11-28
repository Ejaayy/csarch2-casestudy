// Small building blocks shared by the three cabinet screens.
import type { ReactNode } from "react";
import type { EngineState } from "./useSimulation";
import type { NumberView, OperandFormat } from "../python/types";

/** "11111011" -> "1111 1011" (same rule as engine/common.py group()) */
export function groupBits(bits: string, size = 4) {
  const head = bits.length % size;
  const parts = head ? [bits.slice(0, head)] : [];
  for (let i = head; i < bits.length; i += size) parts.push(bits.slice(i, i + size));
  return parts.join(" ");
}

export function EngineStatus({ state }: { state: EngineState }) {
  if (state === "ready") return null;
  return (
    <p className={"engine-status " + state} role="status">
      {state === "loading"
        ? "Booting Python engine… (first visit downloads ~10 MB, then it is cached)"
        : "The Python engine could not load. Check your connection and reload the page."}
    </p>
  );
}

export function ErrorMessage({ error }: { error: string | null | undefined }) {
  if (!error) return null;
  return (
    <p className="sim-error" role="alert">
      ⚠ {error}
    </p>
  );
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

export function FormatPicker({
  value,
  onChange,
}: {
  value: OperandFormat;
  onChange: (format: OperandFormat) => void;
}) {
  return (
    <Field label="Input format">
      <select value={value} onChange={(e) => onChange(e.target.value as OperandFormat)}>
        <option value="decimal">Decimal</option>
        <option value="binary">Binary</option>
      </select>
    </Field>
  );
}

/** One labelled number in grouped binary and decimal. */
export function NumberRow({ label, value, strong }: { label: string; value: NumberView; strong?: boolean }) {
  return (
    <div className={"number-row" + (strong ? " strong" : "")}>
      <dt>{label}</dt>
      <dd>
        <code className="bits">{groupBits(value.binary)}</code>
        <span>= {value.decimal}</span>
      </dd>
    </div>
  );
}
