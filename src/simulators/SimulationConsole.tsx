import type { FormEventHandler, ReactNode } from "react";
import type { EngineResponse } from "../python/types";
import type { EngineState } from "./useSimulation";
import { TraceViewer } from "./TraceViewer";

interface Props {
  sim: {
    engine: EngineState;
    busy: boolean;
    response?: EngineResponse<unknown>;
    runtimeError?: string;
  };
  command: string;
  onSubmit: FormEventHandler;
  controls: ReactNode;
  children: ReactNode;
}

function Signal({
  title,
  children,
  warning = false,
}: {
  title: string;
  children: ReactNode;
  warning?: boolean;
}) {
  return (
    <div
      className={"signal" + (warning ? " warning" : "")}
      role={warning ? "alert" : "status"}
    >
      <span className="signal-chip" aria-hidden="true">
        {warning ? "!" : "›_"}
      </span>
      <strong>{title}</strong>
      <div>{children}</div>
    </div>
  );
}

export function SimulationConsole({
  sim,
  command,
  onSubmit,
  controls,
  children,
}: Props) {
  const { engine, response, busy, runtimeError } = sim;
  const error = runtimeError || response?.error;
  const stub = error?.startsWith("Not implemented yet:");
  const failed = engine === "failed";
  let output: ReactNode;
  if (failed) {
    output = (
      <Signal title="Python unavailable" warning>
        Check your connection, then{" "}
        <button className="inline-action" onClick={() => location.reload()}>
          reload this cabinet
        </button>
        .
      </Signal>
    );
  } else if (engine === "loading") {
    output = (
      <Signal title="Starting Python">
        Loading the browser runtime. The first visit takes longer.
      </Signal>
    );
  } else if (busy) {
    output = <Signal title="Executing">Waiting for the Python engine.</Signal>;
  } else if (error) {
    const internal = runtimeError || error.startsWith("Internal error:");
    output = (
      <Signal
        title={
          stub
            ? "Algorithm pending"
            : internal
              ? "Execution error"
              : "Check input"
        }
        warning
      >
        {error}
      </Signal>
    );
  } else if (response?.ok) {
    output = (
      <div className="result-content">
        <span role="status" className="sr-only">
          Calculation complete.
        </span>
        {children}
      </div>
    );
  } else {
    output = (
      <Signal title="Awaiting execution">
        Press {command} to display the result.
      </Signal>
    );
  }

  return (
    <div className="sim">
      <section className="input-deck" aria-labelledby="input-title">
        <div className="panel-title">
          <h2 id="input-title">Input console</h2>
          <i className="vent" aria-hidden="true" />
        </div>
        <form onSubmit={onSubmit} className="sim-form">
          <fieldset disabled={busy}>
            <legend className="sr-only">Input configuration</legend>
            {controls}
          </fieldset>
          <button className="run" disabled={engine !== "ready" || busy}>
            <span aria-hidden="true">▶</span> {command}
          </button>
        </form>
      </section>
      <section className="output-deck" aria-labelledby="monitor-title">
        <div className="panel-title">
          <h2 id="monitor-title">Output monitor</h2>
          <span className={"runtime " + engine}>
            <i />
            Python {engine === "failed" ? "offline" : engine}
          </span>
        </div>
        <div className="phosphor">{output}</div>
      </section>
      <TraceViewer
        steps={response?.steps}
        columns={response?.columns}
        complete={response?.ok}
      />
    </div>
  );
}
