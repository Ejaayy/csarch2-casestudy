import type { ReactNode } from "react";
import type { NumberView, OperandFormat } from "../python/types";

/** Preserve leading zeros, the division shift slot, and free-text trace cells. */
export function groupBits(value: string) {
  if (!/^[01_]+$/.test(value)) return value;
  const head = value.length % 4;
  const groups = head ? [value.slice(0, head)] : [];
  for (let i = head; i < value.length; i += 4)
    groups.push(value.slice(i, i + 4));
  return groups.join(" ");
}

export function BinaryValue({
  value,
  cells = false,
}: {
  value: string;
  cells?: boolean;
}) {
  const grouped = groupBits(value);
  if (value.length > 128 && /^[01_]+$/.test(value)) {
    return (
      <details className="long-word">
        <summary>
          <code>
            {groupBits(value.slice(0, 8))} … {groupBits(value.slice(-8))}
          </code>{" "}
          <span>{value.length} bits</span>
        </summary>
        <code className="bits">{grouped}</code>
      </details>
    );
  }
  if (!cells || !/^[01_]{1,32}$/.test(value))
    return <code className="bits">{grouped}</code>;
  return (
    <code className="bits bit-cells">
      <span className="sr-only">{value}</span>
      {grouped.split(" ").map((word, i) => (
        <span className="nibble" key={i} aria-hidden="true">
          {Array.from(word, (bit, j) => (
            <span className={bit === "1" ? "high" : undefined} key={j}>
              {bit}
            </span>
          ))}
        </span>
      ))}
    </code>
  );
}

export function Field({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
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
      <select
        value={value}
        onChange={(e) => onChange(e.target.value as OperandFormat)}
      >
        <option value="decimal">Decimal</option>
        <option value="binary">Binary</option>
      </select>
    </Field>
  );
}

export function NumberRow({
  label,
  value,
  strong,
}: {
  label: string;
  value: NumberView;
  strong?: boolean;
}) {
  return (
    <div className={"number-row" + (strong ? " strong" : "")}>
      <dt>{label}</dt>
      <dd>
        <BinaryValue value={value.binary} cells={strong} />
        <span>Decimal {value.decimal}</span>
      </dd>
    </div>
  );
}
