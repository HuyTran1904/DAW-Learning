import { test, expect } from "vitest";
import type { MidiRegion } from "./models";
import { compare, match, timeAt } from "./dawCompare";
const a: MidiRegion = {
  ppq: 480,
  notes: [
    {
      name: "Bass",
      channel: 2,
      lane: 1,
      tick: 360,
      length: 480,
      velocity: 72,
      pitch: 40,
    },
    {
      name: "Bass",
      channel: 2,
      lane: 1,
      tick: 1440,
      length: 240,
      velocity: 71,
      pitch: 40,
    },
    {
      name: "Keys",
      channel: 1,
      lane: 2,
      tick: 0,
      length: 480,
      velocity: 88,
      pitch: 65,
    },
  ],
  tempo: [{ tick: 0, micros: 625000 }],
  end: 7680,
  implicit: false,
  controls: false,
  overlapping: false,
};
const b: MidiRegion = {
  ...a,
  ppq: 960,
  end: 15360,
  notes: [
    {
      name: "P",
      channel: 1,
      lane: 1,
      tick: 0,
      length: 960,
      velocity: 88,
      pitch: 65,
    },
    {
      name: "B",
      channel: 2,
      lane: 2,
      tick: 720,
      length: 960,
      velocity: 72,
      pitch: 40,
    },
    {
      name: "B",
      channel: 2,
      lane: 2,
      tick: 2880,
      length: 480,
      velocity: 71,
      pitch: 40,
    },
  ],
};
test("T03 T05 T10", () => {
  expect(Object.keys(match(a, b))).toHaveLength(2);
  expect(compare(a, b, match(a, b))).toEqual([]);
  expect(timeAt(b, 8)).toBe(5);
  expect(
    timeAt({ ...b, tempo: [...b.tempo, { tick: 3840, micros: 500000 }] }, 8),
  ).toBe(4.5);
  const moved = {
    ...b,
    notes: b.notes.map((n) => ({ ...n, tick: n.tick + 240 })),
  };
  expect(compare(a, moved, match(a, moved)).map((x) => x.layer)).toEqual([
    "Cả vùng",
  ]);
});
test.each([
  ["Trường độ", { length: 720 }],
  ["Velocity", { velocity: 99 }],
  ["Vị trí", { tick: 800 }],
  ["Cao độ", { pitch: 42 }],
  ["Xóa", null],
] as const)("T04 %s", (kind, update) => {
  const n = structuredClone(b);
  if (update) Object.assign(n.notes[1], update);
  else n.notes.splice(1, 1);
  const changes = compare(a, n, match(a, n));
  expect(changes).toHaveLength(1);
  expect(changes[0].text.startsWith(kind)).toBe(true);
  expect(changes[0].beat).toBe(0.75);
});
