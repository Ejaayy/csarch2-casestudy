// TypeScript mirror of the JSON the Python engine returns.
// Source of truth: the docstrings in engine/*.py. If you change a result shape
// in Python, change the matching type here so the UI keeps compiling.
//
// Every number is a string: Python ints can be any size, JavaScript numbers
// cannot (they lose precision above 2^53).

export interface Step {
  title: string;
  action: string;
  /** column name -> bit string, e.g. { A: "0110", Q: "1101" } */
  registers: Record<string, string>;
  /** columns that changed in this step */
  highlight: string[];
  note: string | null;
}

export interface EngineResponse<R> {
  ok: boolean;
  error: string | null;
  /** Python traceback, only set for "Internal error" */
  debug?: string | null;
  result: R | null;
  columns: string[];
  steps: Step[];
}

export interface NumberView {
  decimal: string;
  binary: string;
}

// ---- Cabinet 01: engine/conversion.py --------------------------------------
export interface ConvertInput {
  value: string;
  bits: string;
}
export interface Encoding {
  ok: boolean;
  binary: string | null;
  min: string;
  max: string;
  error: string | null;
}
export interface ConvertResult {
  value: string;
  bits: number;
  unsigned: Encoding;
  signed: Encoding;
}

// ---- Cabinet 02: engine/multiplication.py ----------------------------------
export type OperandFormat = "decimal" | "binary";
export interface MultiplyInput {
  multiplicand: string;
  multiplier: string;
  format: OperandFormat;
  bits: string;
}
export interface MultiplyResult {
  bits: number;
  multiplicand: NumberView;
  multiplier: NumberView;
  product: NumberView;
}

// ---- Cabinet 03: engine/division.py ----------------------------------------
export interface DivideInput {
  dividend: string;
  divisor: string;
  format: OperandFormat;
  bits: string;
}
export interface DivideResult {
  bits: number;
  dividend: NumberView;
  divisor: NumberView;
  quotient: NumberView;
  remainder: NumberView;
  corrected: boolean;
}

/** operation name (keys of OPERATIONS in engine/api.py) -> input/result types */
export interface Operations {
  convert: { input: ConvertInput; result: ConvertResult };
  multiply: { input: MultiplyInput; result: MultiplyResult };
  divide: { input: DivideInput; result: DivideResult };
}
