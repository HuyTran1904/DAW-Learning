import type { SectionLevel } from "./models";

// The Python reader uses round() for half-second grid points.
function frame(t: number, rate: number) {
  const x = t * rate,
    whole = Math.floor(x);
  return x - whole === 0.5 ? whole + (whole % 2) : Math.round(x);
}

export function checkAlignment(
  reference: SectionLevel[],
  rate: number,
  other: SectionLevel[],
  otherRate: number,
) {
  return (
    rate > 0 &&
    rate === otherRate &&
    reference.length > 0 &&
    reference.length === other.length &&
    reference.every((s, i) => {
      const t = other[i];
      return (
        t.name === s.name &&
        t.start === s.start &&
        t.end === s.end &&
        t.levels.length === s.levels.length &&
        t.levels.every((v) => v === null || Number.isFinite(v))
      );
    })
  );
}

export function activity(
  stems: SectionLevel[],
  threshold: number,
  rate: number,
) {
  if (!stems.length || !rate || !Number.isFinite(threshold))
    throw Error("Cần các bè cùng mốc");
  const s = stems[0],
    start = frame(s.start, rate),
    end = frame(s.end, rate);
  const lengths = stems.map(() => 0);
  let peak = 0,
    cursor = start;
  let bin = Math.floor(2 * s.start);
  if (frame((bin + 1) / 2, rate) <= start) bin++;
  for (let i = 0; i < s.levels.length; i++) {
    const next = Math.min(frame((bin + i + 1) / 2, rate), end);
    let count = 0;
    stems.forEach((stem, j) => {
      const v = stem.levels[i];
      if (v != null && v >= threshold) {
        lengths[j] += next - cursor;
        count++;
      }
    });
    peak = Math.max(peak, count);
    cursor = next;
  }
  if (cursor !== end || end <= start) throw Error("Thiếu mốc đo");
  return {
    peak,
    mean: lengths.reduce((a, b) => a + b, 0) / (end - start),
    percent: lengths.map((n) => Math.round((100 * n) / (end - start))),
  };
}
