import type { CSSProperties, KeyboardEvent } from "react";
import { sceneSize, type Cabinet } from "../cabinets";
import { DiagnosticDisplay } from "./DiagnosticDisplay";

interface Props {
  cabinet: Cabinet;
  onEnter: () => void;
  onNavigate: (direction: number) => void;
  onHighlight: () => void;
  active: boolean;
  entering: boolean;
}
function placement(
  [x, y, w, h]: Cabinet["bounds"],
  [width, height]: readonly number[],
): CSSProperties {
  return {
    left: (x / width) * 100 + "%",
    top: (y / height) * 100 + "%",
    width: (w / width) * 100 + "%",
    height: (h / height) * 100 + "%",
  };
}
export function ArcadeCabinet({
  cabinet: c,
  onEnter,
  onNavigate,
  onHighlight,
  active,
  entering,
}: Props) {
  const size = c.bounds.slice(2);
  function key(event: KeyboardEvent) {
    if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
      event.preventDefault();
      onNavigate(event.key === "ArrowRight" ? 1 : -1);
    }
  }
  return (
    <a
      id={"cab-" + c.id}
      className={
        "cabinet" + (active ? " selected" : "") + (entering ? " engaging" : "")
      }
      style={
        {
          ...placement(c.bounds, sceneSize),
          "--accent": c.color,
        } as CSSProperties
      }
      href={"#" + c.route}
      aria-label={"Enter cabinet " + c.id + ", " + c.label}
      onKeyDown={key}
      onPointerEnter={(e) => {
        if (e.pointerType === "mouse") onHighlight();
      }}
      onFocus={onHighlight}
      onClick={(event) => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)
          return;
        event.preventDefault();
        onEnter();
      }}
    >
      <span className="chassis">
        <img className="machine" src={c.artwork} alt="" draggable="false" />
        <span
          className="marquee"
          style={placement(c.lightbox, size)}
          aria-hidden="true"
        >
          <span className="marquee-meta">
            <i />
            {c.id} / {c.marquee[0]}
            <i />
          </span>
          <strong>{c.marquee[1]}</strong>
        </span>
        <span className="crt" style={placement(c.screen, size)}>
          <DiagnosticDisplay
            mode={c.mode}
            id={c.id}
            selected={active}
            entering={entering}
          />
        </span>
        <span className="start-lamp" style={placement(c.lamp, size)} />
      </span>
    </a>
  );
}
