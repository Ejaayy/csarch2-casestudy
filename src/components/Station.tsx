import { useEffect, useRef, type CSSProperties } from "react";
import type { Cabinet } from "../cabinets";
export function Station({ cabinet }: { cabinet: Cabinet }) {
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => title.current?.focus(), [cabinet]);
  return (
    <section
      className="station"
      style={{ "--accent": cabinet.color } as CSSProperties}
    >
      <div className="terminal">
        <small>CABINET {cabinet.id} / STANDBY</small>
        <h1 ref={title} tabIndex={-1}>
          {cabinet.label}
        </h1>
        <p>{cabinet.description}</p>
        <p>Simulation in development.</p>
        <a href="#/">Return to arcade</a>
      </div>
    </section>
  );
}
