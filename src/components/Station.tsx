import { useEffect, useRef, type CSSProperties } from "react";
import type { Cabinet } from "../cabinets";
import { simulators } from "../simulators";

export function Station({ cabinet }: { cabinet: Cabinet }) {
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus(), [cabinet]);
  const Simulator = simulators[cabinet.mode];
  return (
    <section className="station" style={{ "--accent": cabinet.color } as CSSProperties}>
      <div className="terminal sim-terminal">
        <small>CABINET {cabinet.id}</small>
        <h1 ref={title} tabIndex={-1}>
          {cabinet.label}
        </h1>
        <p>{cabinet.description}</p>
        <Simulator />
        <a href="#/">Return to arcade</a>
      </div>
    </section>
  );
}
