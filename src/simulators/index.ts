// Which screen mounts inside which cabinet (keyed by Cabinet.mode in src/cabinets.ts).
import type { ComponentType } from "react";
import type { DisplayMode } from "../cabinets";
import { ConversionSim } from "./ConversionSim";
import { DivisionSim } from "./DivisionSim";
import { MultiplicationSim } from "./MultiplicationSim";
import "./simulators.css";

export const simulators: Record<DisplayMode, ComponentType> = {
  encoding: ConversionSim,
  multiplier: MultiplicationSim,
  division: DivisionSim,
};
