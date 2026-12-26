import { isAbsolute, join } from "node:path";

// Historical runs use a label as the filename prefix. Isolated runs pass a
// directory instead. Keep those screenshots inside that run on every OS.
export function capturePrefix(group: string): string {
  const stage = process.env.PC_STAGE || "pc";
  return isAbsolute(stage)
    ? join(stage, group, "pc")
    : join("..", ".local-grading", group, stage);
}
