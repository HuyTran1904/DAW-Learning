import { it, expect } from "vitest";
import { exercise, trials, type Trial } from "./trials10";
import { inspectPcm } from "./pcm10";
import { monoClip } from "./comparison10";
import { guides } from "./flGuides";
it("connects 15 FL guides to real exercises", () => {
  expect(guides).toHaveLength(15);
  for (const g of guides) {
    expect(g[5] in trials).toBe(true);
    expect(g[2].split("|")).toHaveLength(3);
    expect(g[3].split("|")).toHaveLength(3);
  }
});
for (const t of Object.keys(trials) as Trial[])
  it("measurable change · " + t, () => {
    const v =
      t === "Mức giọng"
        ? new Float32Array(96000).map((_, i) => 0.1 * Math.sin(i * 0.11))
        : undefined;
    if (v) expect(() => exercise(t, "Cùng nền", false)).toThrow();
    for (const c of ["Tín hiệu", "Nhạc cụ", "Cùng nền"] as const)
      for (const subtle of [true, false]) {
        const [a, b] = exercise(t, c, subtle, v);
        const diff = Math.max(
          ...a.channels.map(
            (ch, k) => inspectPcm(ch.map((x, i) => x - b.channels[k][i])).rms,
          ),
        );
        expect(diff, c + subtle).toBeGreaterThan(0.000001);
        for (const clip of [a, b])
          for (const ch of clip.channels) {
            expect(ch.length).toBe(96000);
            expect(inspectPcm(ch).peak).toBeLessThan(0.91);
          }
        if (t === "Triệt pha" && c !== "Cùng nền")
          expect(inspectPcm(monoClip(b).channels[0]).peak).toBe(0);
      }
  });
