import { useEffect, useRef, type CSSProperties } from "react";
import type { Cabinet } from "../cabinets";
import { simulators } from "../simulators";

export function Station({ cabinet }: { cabinet: Cabinet }) {
  const title = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    title.current?.focus({ preventScroll: true });
    document.title = cabinet.label + " · Binary Arcade";
    return () => {
      document.title = "Binary Arcade · Integer Machine";
    };
  }, [cabinet]);
  const Simulator = simulators[cabinet.mode];

  return (
    <section
      className="station"
      aria-labelledby="station-title"
      style={{ "--accent": cabinet.color } as CSSProperties}
    >
      <div className="console">
        <a className="return-link" href="#/">
          <span aria-hidden="true">◀</span> Return to arcade
        </a>
        <div className="cabinet-heading">
          <div>
            <span className="cabinet-id">CABINET {cabinet.id}</span>
            <h1 id="station-title" tabIndex={-1} ref={title}>
              {cabinet.label}
            </h1>
            <p>{cabinet.description}</p>
          </div>
          <div className="cabinet-portrait" aria-hidden="true">
            <img src={cabinet.artwork} alt="" />
          </div>
        </div>
        <Simulator />
      </div>
    </section>
  );
}
