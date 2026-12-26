import { describe, it, expect } from "vitest";
import { wave24 } from "./pcm10";
import { excerpt, openWave, secondsOf, windowStats, dbfs } from "./wavWindow10";

function file(bits = 16, kind = 1, extended = false) {
  const size = (8000 * bits) / 8,
    offset = 54 + (extended ? 24 : 0);
  const data = new DataView(new ArrayBuffer(offset + size));
  function tag(at: number, name: string) {
    Array.from(name).forEach((v, i) => data.setUint8(at + i, v.charCodeAt(0)));
  }
  tag(0, "RIFF");
  data.setUint32(4, data.byteLength - 8, true);
  tag(8, "WAVEJUNK");
  data.setUint32(16, 1, true);
  tag(22, "fmt ");
  data.setUint32(26, offset - 38, true);
  data.setUint16(30, extended ? 65534 : kind, true);
  data.setUint16(32, 1, true);
  data.setUint32(34, 8000, true);
  data.setUint32(38, size, true);
  data.setUint16(42, bits / 8, true);
  data.setUint16(44, bits, true);
  if (extended) {
    data.setUint16(46, 22, true);
    data.setUint16(48, bits, true);
    data.setUint32(54, kind, true);
    new Uint8Array(data.buffer, 58, 12).set([
      0, 0, 16, 0, 128, 0, 0, 170, 0, 56, 155, 113,
    ]);
  }
  tag(offset - 8, "data");
  data.setUint32(offset - 4, size, true);
  return { data, offset, blob: () => new Blob([data.buffer]) };
}
describe("local WAV windows", () => {
  it("loads a bounded range from stereo PCM24 with signed low bytes", async () => {
    const a = new Float32Array(48000),
      b = new Float32Array(48000);
    a.set([-1, 0.5, -1 / 8388608], 24000);
    b[35999] = 1;
    const raw = new Blob([wave24([a, b], 48000)]);
    const slices: number[] = [];
    class Local extends Blob {
      override slice(start = 0, end = this.size) {
        slices.push(end - start);
        return super.slice(start, end);
      }
    }
    const wav = await openWave(new Local([raw]));
    expect(secondsOf(wav)).toBe(1);
    const c = await excerpt(wav, 0.5, 0.25);
    expect(Math.max(...slices)).toBe(12000 * 6);
    expect([...c.channels[0].slice(0, 3)]).toEqual([-1, 0.5, -1 / 8388608]);
    expect(c.channels[1][11999]).toBe(8388607 / 8388608);
    expect(windowStats(c)).toMatchObject({ peak: 1, first: 0, tail: 0 });
  });
  it.each([16, 32])(
    "skips an odd ancillary chunk and measures PCM%i",
    async (bits) => {
      const f = file(bits);
      if (bits === 16) f.data.setInt16(f.offset + 4000, -16384, true);
      else f.data.setInt32(f.offset + 8000, -1073741824, true);
      const wav = await openWave(f.blob());
      const c = await excerpt(wav, 0, 0.5);
      expect(windowStats(c)).toEqual({
        peak: 0.5,
        rms: Math.sqrt(0.25 / 4000),
        first: 0.25,
        tail: 1999 / 8000,
      });
      expect(windowStats(await excerpt(wav, 0.5, 0.5))).toEqual({
        peak: 0,
        rms: 0,
        first: null,
        tail: null,
      });
      expect(dbfs(0.5)).toBe("-6.0 dBFS");
    },
  );
  it("preserves float headroom and rejects nonfinite PCM and unrelated GUIDs", async () => {
    const f = file(32, 3, true);
    f.data.setFloat32(f.offset, 1.3, true);
    f.data.setFloat32(f.offset + 20000, NaN, true);
    const wav = await openWave(f.blob());
    expect(windowStats(await excerpt(wav, 0, 0.5)).peak).toBeCloseTo(1.3);
    await expect(excerpt(wav, 0.5, 0.5)).rejects.toThrow();
    f.data.setUint8(64, 13);
    await expect(openWave(f.blob())).rejects.toThrow();
  });
  it("rejects unsupported rates, truncated chunks and out-of-range excerpts", async () => {
    const f = file(),
      wav = await openWave(f.blob());
    for (const [start, duration] of [
      [0, 0.1],
      [0.6, 0.5],
      [0, 13],
      [-1, 0.4],
      [NaN, 0.5],
    ])
      await expect(excerpt(wav, start, duration)).rejects.toThrow();
    await expect(openWave(f.blob().slice(0, -1))).rejects.toThrow();
    f.data.setUint32(34, 192000, true);
    await expect(openWave(f.blob())).rejects.toThrow();
    await expect(openWave(file(16, 3).blob())).rejects.toThrow();
  });
});
