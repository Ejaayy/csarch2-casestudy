type Rect = readonly [left: number, top: number, width: number, height: number];
export type DisplayMode = "encoding" | "multiplier" | "division";
export const sceneSize = [1672, 941] as const;
export interface Cabinet {
  id: string;
  label: string;
  marquee: readonly [family: string, title: string];
  mode: DisplayMode;
  route: string;
  color: string;
  artwork: string;
  bounds: Rect;
  // Hotspots use pixels relative to the top-left of the cabinet sprite.
  screen: Rect;
  lightbox: Rect;
  lamp: Rect;
  description: string;
}
export const cabinets: Cabinet[] = [
  {
    id: "01",
    label: "Integer conversion",
    marquee: ["Integer", "Conversion"],
    mode: "encoding",
    route: "/integer-conversion",
    color: "#65efff",
    artwork: "/art/cabinet-01.webp",
    bounds: [274, 181, 383, 621],
    screen: [67, 132, 244, 170],
    lightbox: [44, 23, 271, 55],
    lamp: [276, 347, 21, 9],
    description:
      "This station is reserved for decimal-to-binary conversion with selectable data sizes and signed or unsigned output.",
  },
  {
    id: "02",
    label: "Binary multiplication",
    marquee: ["Binary", "Multiplication"],
    mode: "multiplier",
    route: "/binary-multiplication",
    color: "#c7a5ff",
    artwork: "/art/cabinet-02.webp",
    bounds: [667, 181, 358, 620],
    screen: [56, 132, 246, 170],
    lightbox: [38, 23, 280, 55],
    lamp: [288, 347, 21, 9],
    description:
      "This station is reserved for a step-by-step sequential circuit binary multiplier.",
  },
  {
    id: "03",
    label: "Binary division",
    marquee: ["Binary", "Division"],
    mode: "division",
    route: "/binary-division",
    color: "#ff8bc4",
    artwork: "/art/cabinet-03.webp",
    bounds: [1037, 181, 385, 620],
    screen: [69, 132, 245, 170],
    lightbox: [68, 23, 274, 55],
    lamp: [313, 347, 21, 9],
    description:
      "This station is reserved for step-by-step non-restoring division with decimal or binary inputs.",
  },
];
