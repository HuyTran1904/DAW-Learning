import { expect, it } from "vitest";
import { arrangePiece, emptyPiece, tone } from "./foundationScore";
import { keys } from "./FoundationSound";
import { render } from "./audio";
import { wave24 } from "./pcm10";

it("begins with silence and keeps bars separate", () => {
  const piece = emptyPiece();
  expect(arrangePiece(piece).notes).toHaveLength(0);
  piece.bars[15].kick = 8;
  expect(arrangePiece(piece).notes[0].tick).toBe(63 * 480);
  expect(arrangePiece(piece, 15, 1).notes[0].tick).toBe(3 * 480);
  expect(arrangePiece(piece).beats).toBe(64);
});
it("uses the actual scale for three stacked notes and the melody", () => {
  const piece = emptyPiece();
  piece.tonic = 7;
  piece.bars[0].harmony = 2;
  expect(arrangePiece(piece).notes.map((n) => n.pitch % 12)).toEqual([9, 0, 4]);
  piece.minor = true;
  expect(tone(piece, 3) - tone(piece, 1)).toBe(3);
  expect(tone(piece, 8) - tone(piece, 1)).toBe(12);
});
it("repeats the same authored material with deterministic WAV frames", () => {
  const score = keys([60, 64, 67], true);
  const data = new Uint8Array(wave24([render(score, 44100)], 44100));
  expect(data.slice(44).some((n) => n > 0)).toBe(true);
  expect(
    new Uint8Array(wave24([render(score, 44100)], 44100)).every(
      (n, i) => n === data[i],
    ),
  ).toBe(true);
  expect(keys([60, 64, 67]).notes.map((n) => n.tick)).toEqual([0, 480, 960]);
});

it("keeps exact offsets and pitches of the inserted clip on a new key", () => {
  const d = emptyPiece();
  const notes = keys([53, 57, 62], true).notes.map((n, i) => ({
    ...n,
    tick: 120 + i * 160,
    length: 115,
  }));
  d.bars[8].clip = { version: 1, layer: "voicing", notes };
  d.tonic = 9;
  expect(arrangePiece(d, 8, 1).notes).toEqual(notes);
  expect(arrangePiece(d).notes.map((n) => n.tick)).toEqual([
    15480, 15640, 15800,
  ]);
  expect(render(arrangePiece(d, 8, 1), 44100).some((x) => x !== 0)).toBe(true);
});

it("resolves inversions and isolates the actual low parts without changing source", () => {
  const d = emptyPiece();
  Object.assign(d.bars[0], {
    harmony: 1,
    inversion: 1,
    kick: 5,
    accent: 1,
    bass: [1, 0, 1, 0],
  });
  expect(arrangePiece(d, 0, 1, "chords").notes.map((n) => n.pitch)).toEqual([
    52, 55, 60,
  ]);
  expect(arrangePiece(d, 0, 1, "bottom").notes.map((n) => n.pitch)).toEqual([
    52,
  ]);
  expect(arrangePiece(d, 0, 1, "pair").notes.map((n) => n.tick)).toEqual([
    0, 0, 960, 960,
  ]);
  expect(arrangePiece(d, 0, 1, "kick").notes.map((n) => n.velocity)).toEqual([
    110, 80,
  ]);
});
