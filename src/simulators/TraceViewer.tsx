import { useEffect, useRef, useState } from "react";
import type { Step } from "../python/types";
import { BinaryValue } from "./shared";

const STEP_MS = 900;
const EMPTY: Step[] = [];

export function TraceViewer({
  columns = [],
  steps = EMPTY,
  complete,
}: {
  columns?: string[];
  steps?: Step[];
  complete?: boolean;
}) {
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const viewport = useRef<HTMLDivElement>(null);
  const row = useRef<HTMLTableRowElement>(null);
  const last = steps.length - 1;
  const current = steps[index];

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
    const timer = window.setTimeout(() => setIndex(index + 1), STEP_MS);
    return () => window.clearTimeout(timer);
  }, [playing, index, last]);

  useEffect(() => {
    // Track the current row inside the table, without scrolling the page.
    const box = viewport.current;
    if (box && row.current) {
      const delta =
        row.current.getBoundingClientRect().bottom -
        box.getBoundingClientRect().bottom;
      if (delta > 0) box.scrollTop += delta + 2;
    }
  }, [index]);

  function seek(position: number) {
    setPlaying(false);
    setIndex(position);
  }

  return (
    <section className="trace" aria-labelledby="trace-title">
      <div className="panel-title">
        <h2 id="trace-title">Execution trace</h2>
        <span className="trace-count" aria-live="polite">
          {current ? `Step ${index + 1} / ${steps.length}` : "0 steps"}
        </span>
      </div>
      <div className="trace-body">
        {current ? (
          <>
            <div className="trace-now" aria-live="polite">
              <strong>{current.title}</strong>
              <p>{current.action}</p>
              {current.note && <small>{current.note}</small>}
            </div>
            {columns.length > 0 && (
              <dl className="registers" aria-label="Current registers">
                {columns.map((c) => (
                  <div
                    key={c}
                    className={current.highlight.includes(c) ? "changed" : ""}
                  >
                    <dt>
                      {c}{" "}
                      {current.highlight.includes(c) && <small>changed</small>}
                    </dt>
                    <dd>
                      <BinaryValue value={current.registers[c] ?? ""} cells />
                    </dd>
                  </div>
                ))}
              </dl>
            )}
          </>
        ) : (
          <p className="trace-idle">
            {complete
              ? "Python returned no execution steps for this result."
              : "Playback becomes available when Python returns execution steps."}
          </p>
        )}
        <div className="trace-controls" role="group" aria-label="Playback">
          <button
            onClick={() => seek(0)}
            disabled={!current || (index === 0 && !playing)}
          >
            Reset
          </button>
          <button
            onClick={() => seek(index - 1)}
            disabled={!current || index === 0}
          >
            Previous
          </button>
          <button
            onClick={() => setPlaying(!playing)}
            disabled={!current || index >= last}
          >
            {playing ? "Ⅱ Pause" : "▶ Play"}
          </button>
          <button
            onClick={() => seek(index + 1)}
            disabled={!current || index >= last}
          >
            Next
          </button>
          <button
            onClick={() => seek(last)}
            disabled={!current || index >= last}
          >
            Show all steps
          </button>
        </div>
      </div>
      {current && (
        <div
          ref={viewport}
          className="trace-scroll"
          tabIndex={0}
          role="region"
          aria-label="Step-by-step solution table"
        >
          <table>
            <thead>
              <tr>
                <th scope="col">Step</th>
                {columns.map((c) => (
                  <th scope="col" key={c}>
                    {c}
                  </th>
                ))}
                <th scope="col">Operation</th>
              </tr>
            </thead>
            <tbody>
              {steps.slice(0, index + 1).map((step, i) => (
                <tr
                  key={i}
                  ref={i === index ? row : undefined}
                  className={i === index ? "current" : undefined}
                >
                  <th scope="row">
                    <button
                      aria-current={i === index ? "step" : undefined}
                      onClick={() => seek(i)}
                    >
                      {i + 1}. {step.title}
                    </button>
                  </th>
                  {columns.map((c) => (
                    <td
                      key={c}
                      className={step.highlight.includes(c) ? "changed" : ""}
                    >
                      {step.highlight.includes(c) && (
                        <span className="sr-only">Changed. </span>
                      )}
                      <BinaryValue value={step.registers[c] ?? ""} />
                    </td>
                  ))}
                  <td>{step.action}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
