import { createRoot } from "react-dom/client";
import { useState, useEffect, useRef, type CSSProperties } from "react";
import "@fontsource/press-start-2p/latin-400.css";
import "./style.css";
import { cabinets, sceneSize, type Cabinet } from "./cabinets";
import { ArcadeCabinet } from "./components/ArcadeCabinet";
import { AudioControl } from "./components/AudioControl";
import { Icon } from "./components/Icon";
import { Station } from "./components/Station";

const readRoute = () => cabinets.find((c) => "#" + c.route === location.hash);
function App() {
  const [station, setStation] = useState(readRoute);
  const [entering, setEntering] = useState<Cabinet>();
  const [returning, setReturning] = useState(false);
  const [active, setActive] = useState(0);
  const [fullscreen, setFullscreen] = useState(false);
  const timer = useRef<number | undefined>(undefined);
  const last = useRef(readRoute());
  useEffect(() => {
    function route() {
      window.clearTimeout(timer.current);
      const next = readRoute();
      if (!next && last.current) {
        setReturning(true);
        const returning = last.current;
        setActive(cabinets.indexOf(returning));
        requestAnimationFrame(() =>
          document.getElementById("cab-" + returning.id)?.focus(),
        );
      }
      setStation(next);
      last.current = next;
      setEntering(undefined);
    }
    function full() {
      setFullscreen(Boolean(document.fullscreenElement));
    }
    window.addEventListener("hashchange", route);
    document.addEventListener("fullscreenchange", full);
    return () => {
      window.removeEventListener("hashchange", route);
      document.removeEventListener("fullscreenchange", full);
      window.clearTimeout(timer.current);
    };
  }, []);
  function select(index: number, focus = false) {
    const next = (index + cabinets.length) % cabinets.length;
    setActive(next);
    if (focus)
      requestAnimationFrame(() =>
        document.getElementById("cab-" + cabinets[next].id)?.focus(),
      );
  }
  function enter(c: Cabinet) {
    if (entering) return;
    setActive(cabinets.indexOf(c));
    setEntering(c);
    timer.current = window.setTimeout(
      () => {
        location.hash = c.route;
      },
      matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 480,
    );
  }
  useEffect(() => {
    function shortcut(event: KeyboardEvent) {
      if (
        document.activeElement !== document.body ||
        station ||
        entering ||
        event.altKey ||
        event.ctrlKey ||
        event.metaKey ||
        event.repeat
      )
        return;
      if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
        event.preventDefault();
        select(active + (event.key === "ArrowRight" ? 1 : -1), true);
      } else if (event.key === "Enter") {
        document.getElementById("cab-" + cabinets[active].id)?.click();
      }
    }
    window.addEventListener("keydown", shortcut);
    return () => window.removeEventListener("keydown", shortcut);
  }, [active, station, entering]);
  const chosen = cabinets[active];
  const focusCab = entering || chosen;
  const center =
    ((focusCab.bounds[0] + focusCab.bounds[2] / 2) / sceneSize[0]) * 100;
  return (
    <main className="shell">
      <header>
        <span className="brand">
          <Icon name="alien" />
          BINARY ARCADE
        </span>
        <span className="divider" />
        <span className="course">CSARCH2</span>
        <div className="tools">
          <AudioControl />
          {document.fullscreenEnabled && (
            <button
              className="expand"
              aria-label={fullscreen ? "Exit fullscreen" : "Enter fullscreen"}
              aria-pressed={fullscreen}
              onClick={async () => {
                if (document.fullscreenElement) await document.exitFullscreen();
                else await document.documentElement.requestFullscreen();
              }}
            >
              <Icon name="screen" />
            </button>
          )}
        </div>
      </header>
      {station ? (
        <Station key={station.id} cabinet={station} />
      ) : (
        <section
          className={"room" + (entering ? " entering" : returning ? " returning" : "")}
          aria-label="Binary Arcade cabinet selection"
          style={
            {
              "--center": center + "%",
            } as CSSProperties
          }
        >
          <h1 className="sr-only">Binary Arcade — select a cabinet</h1>
          <div className="world">
            <div className="scenery" />
            {cabinets.map((c, i) => (
              <ArcadeCabinet
                key={c.id}
                cabinet={c}
                active={i === active}
                entering={entering === c}
                onHighlight={() => {
                  if (!entering) setActive(i);
                }}
                onEnter={() => enter(c)}
                onNavigate={(d) => select(i + d, true)}
              />
            ))}
          </div>
          <div className="mobile-nav">
            <button
              aria-label="Previous cabinet"
              onClick={() => select(active - 1)}
            >
              ‹
            </button>
            <span aria-live="polite">
              CABINET {chosen.id} / {String(cabinets.length).padStart(2, "0")}
            </span>
            <button
              aria-label="Next cabinet"
              onClick={() => select(active + 1)}
            >
              ›
            </button>
          </div>
        </section>
      )}
      <footer
        style={{ "--accent": (station || chosen).color } as CSSProperties}
      >
        <div className="status">
          <i />
          SYSTEM ONLINE
        </div>
        <div className="guide">
          {station ? (
            <span>CABINET {station.id}</span>
          ) : (
            <>
              <span className="hud-selector" aria-hidden="true">
                {cabinets.map((c, i) => (
                  <i key={c.id} className={active === i ? "lit" : ""} />
                ))}
              </span>
              <strong>{entering ? "CONNECTING" : "CABINET SELECT"}</strong>
              <span className="key-hint">
                <kbd>← →</kbd> Navigate <kbd>Enter</kbd> Start
              </span>
            </>
          )}
        </div>
        <span className="model">
          MACHINE 1 <b>/</b> INTEGER
        </span>
      </footer>
    </main>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
