// Plays back the step-by-step solution returned by Python.
// Works for any cabinet: it only reads `columns` and `steps` (see engine/common.py Trace).
import { useEffect, useState } from "react";
import type { Step } from "../python/types";
import { groupBits } from "./shared";

const STEP_MS = 900;

export function TraceViewer({ columns, steps }: { columns: string[]; steps: Step[] }) {
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const last = steps.length - 1;

  // New solution -> start from the first step.
  useEffect(() => {
    setIndex(0);
    setPlaying(false);
  }, [steps]);

  useEffect(() => {
    if (!playing) return;
    if (index >= last) {
      setPlaying(false);
      return;
    }
    const timer = window.setTimeout(() => setIndex((i) => i + 1), STEP_MS);
    return () => window.clearTimeout(timer);
  }, [playing, index, last]);

  if (!steps.length) return null;
  const current = steps[index];

  return (
    <section className="trace" aria-label="Step-by-step solution">
      <div className="trace-controls">
        <button onClick={() => (setPlaying(false), setIndex(0))} disabled={index === 0}>
          ⏮ Reset
        </button>
        <button onClick={() => (setPlaying(false), setIndex(index - 1))} disabled={index === 0}>
          ◀ Prev
        </button>
        <button onClick={() => setPlaying(!playing)} disabled={index === last && !playing}>
          {playing ? "❚❚ Pause" : "▶ Play"}
        </button>
        <button onClick={() => (setPlaying(false), setIndex(index + 1))} disabled={index === last}>
          Next ▶
        </button>
        <button onClick={() => (setPlaying(false), setIndex(last))} disabled={index === last}>
          Show all ⏭
        </button>
        <span className="trace-count" aria-live="polite">
          Step {index + 1} / {steps.length}
        </span>
      </div>

      <p className="trace-now">
        <b>{current.title}:</b> {current.action}
        {current.note && <small>{current.note}</small>}
      </p>

      <div className="trace-scroll">
        <table>
          <thead>
            <tr>
              <th>Step</th>
              {columns.map((c) => (
                <th key={c}>{c}</th>
              ))}
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {steps.slice(0, index + 1).map((step, i) => (
              <tr key={i} className={i === index ? "current" : undefined} onClick={() => setIndex(i)}>
                <td>{step.title}</td>
                {columns.map((c) => (
                  <td key={c} className={step.highlight.includes(c) ? "changed" : undefined}>
                    <code>{groupBits(step.registers[c] ?? "")}</code>
                  </td>
                ))}
                <td>{step.action}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
