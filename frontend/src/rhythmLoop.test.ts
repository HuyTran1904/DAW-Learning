import { expect, test } from "vitest";
import { beatWindow, beatWav, playbackPosition } from "./rhythmLoop";

// Synthetic four-beat mono float WAV with a fact chunk, like the lesson renderer.
function fixture() {
  const bytes = new Uint8Array(56 + 24000 * 4);
  const view = new DataView(bytes.buffer);
  view.setUint32(0, 0x52494646);
  view.setUint32(4, bytes.length - 8, true);
  view.setUint32(8, 0x57415645);
  view.setUint32(12, 0x666d7420);
  view.setUint32(16, 16, true);
  view.setUint16(20, 3, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, 8000, true);
  view.setUint32(28, 32000, true);
  view.setUint16(32, 4, true);
  view.setUint16(34, 32, true);
  view.setUint32(36, 0x66616374);
  view.setUint32(40, 4, true);
  view.setUint32(44, 24000, true);
  view.setUint32(48, 0x64617461);
  view.setUint32(52, bytes.length - 56, true);
  for (let i = 0; i < 24000; i++)
    view.setFloat32(56 + i * 4, (1 + Math.floor(i / 6000)) / 8, true);
  return bytes;
}

test("loop window follows the selected beat including the end of the slider", () => {
  expect(beatWindow(0.749, 80, 3)).toEqual([0, .75]);
  expect(beatWindow(.75, 80, 3)).toEqual([.75, 1.5]);
  expect(beatWindow(3, 80, 3)).toEqual([2.25, 3]);
});

test("loop has correct PCM frames, fact length and tapered edges without touching the full clip", () => {
  const bytes = fixture();
  const original = bytes.slice();
  for (let beat = 0; beat < 4; beat++) {
    const encoded = beatWav(bytes, beatWindow(.75 * beat, 80, 3));
    const view = new DataView(Uint8Array.from(atob(encoded), c => c.charCodeAt(0)).buffer);
    expect(view.byteLength).toBe(56 + 6000 * 4);
    expect(view.getUint32(4, true)).toBe(view.byteLength - 8);
    expect(view.getUint32(44, true)).toBe(6000);
    expect(view.getUint32(52, true)).toBe(24000);
    expect(view.getFloat32(56, true)).toBe(0);
    expect(view.getFloat32(view.byteLength - 4, true)).toBe(0);
    expect(view.getFloat32(56 + 3000 * 4, true)).toBe((1 + beat) / 8);
  }
  expect(bytes).toEqual(original);
});

test("invalid or non-preview audio cannot be used as a loop", () => {
  const bytes = fixture();
  expect(() => beatWav(bytes, [2.5, 4])).toThrow();
  expect(() => beatWav(bytes.slice(0, -1), [0, .75])).toThrow();
  bytes[20] = 1;
  expect(() => beatWav(bytes, [0, .75])).toThrow();
});

test("a looping media endpoint cannot round into the next beat or shift the next A/B start", () => {
  const range: [number, number] = [.75, 1.5];
  expect(playbackPosition(.74991, range)).toBe(1.499);
  expect(playbackPosition(.75, range)).toBe(.75);
  expect(playbackPosition(.14, range)).toBe(.89);
  expect(playbackPosition(1.5, null)).toBe(1.5);
});
