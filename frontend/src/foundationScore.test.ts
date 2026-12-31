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
