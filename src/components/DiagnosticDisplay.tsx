import type { DisplayMode } from "../cabinets";

// Attract-mode snapshots. These fixed examples keep the lobby independent of simulation code.
function Encoding() {
  return (
    <g>
      <text x="18" y="42">
        DEC / INPUT
      </text>
      <text x="18" y="76" className="digits">
        13
      </text>
      <path className="trace" d="M95 62h31m-7-6 7 6-7 6" />
      <text x="146" y="42">
        HEX
      </text>
      <text x="146" y="76" className="digits">
        0D
      </text>
      <text x="18" y="100">
        BINARY WORD
      </text>
      {"00001101".split("").map((bit, i) => (
        <g key={i} transform={`translate(${18 + i * 26} 108)`}>
          <rect
            width="21"
            height="22"
            fill="currentColor"
            opacity={bit === "1" ? 0.28 : 0.1}
          />
          <text x="10.5" y="16" textAnchor="middle" className="bit">
            {bit}
          </text>
        </g>
      ))}
    </g>
  );
}
function Multiplier() {
  return (
    <g>
      <text x="17" y="43">
        M REGISTER
      </text>
      <text x="143" y="43">
        Q REGISTER
      </text>
      <g className="trace">
        <path d="M18 50h78v26H18z M142 50h78v26h-78z M57 76v19h37 M181 76v19h-37 M94 84h50v23H94z M119 107v12h60" />
        <path className="pulse" d="M57 76v19h37 M181 76v19h-37" />
      </g>
      <text x="57" y="69" textAnchor="middle" className="bit">
        0011
      </text>
      <text x="181" y="69" textAnchor="middle" className="bit">
        0101
      </text>
      <text x="119" y="99" textAnchor="middle">
        ADD
      </text>
      <text x="17" y="130">
        CLK
      </text>
      <path className="trace" d="M48 129h9v-7h10v7h10v-7h10v7h10v-7h10v7h10" />
      <text x="181" y="130">
        SHIFT
      </text>
    </g>
  );
}
function Division() {
  return (
    <g>
      <text x="16" y="43">
        ACCUMULATOR
      </text>
      <text x="225" y="43" textAnchor="end">
        A : Q
      </text>
      <text x="15" y="72" className="register">
        0000
      </text>
      <text x="128" y="72" className="register">
        1100
      </text>
      <path className="trace" d="M117 51v25 M16 82h207" />
      <text x="16" y="100">
        SIGN
      </text>
      <path className="trace" d="M67 98h24V87h37v11h24V87h45v11h27" />
      <text x="16" y="124">
        SHIFT
      </text>
      <path
        className="trace"
        d="M67 122h14v-10h17v10h19v-10h17v10h20v-10h18v10h18v-10h17v10h17"
      />
    </g>
  );
}
const panels = {
  encoding: Encoding,
  multiplier: Multiplier,
  division: Division,
};
const headings = {
  encoding: "WORD ENCODER",
  multiplier: "REGISTER BUS",
  division: "DIVISION TRACE",
};
export function DiagnosticDisplay({
  mode,
  id,
  selected,
  entering,
}: {
  mode: DisplayMode;
  id: string;
  selected: boolean;
  entering: boolean;
}) {
  const Panel = panels[mode];
  return (
    <svg
      viewBox="0 0 240 160"
      preserveAspectRatio="none"
      aria-hidden="true"
      className="diagnostic"
    >
      <text x="15" y="18">
        {headings[mode]}
      </text>
      <text x="225" y="18" textAnchor="end">
        CH.{id}
      </text>
      <path className="rule" d="M14 25h212 M14 138h212" />
      <Panel />
      {selected && (
        <rect className="start-strip" x="14" y="140" width="212" height="18" />
      )}
      <text className="screen-status" x="120" y="153" textAnchor="middle">
        {entering ? "CONNECTING..." : selected ? "▶ PRESS START" : "• STANDBY"}
      </text>
    </svg>
  );
}
