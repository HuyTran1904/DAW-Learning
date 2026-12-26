import { it, expect } from "vitest";
import { renderBuses } from "./audio";
import { inspectPcm } from "./pcm10";
import { arrange, arrangements, midi10, tracks } from "./arrange10";
for (const style of Object.keys(arrangements))
  it("arrangement · " + style, () => {
    for (const bars of [1, 4, 8, 16, 24]) {
      const plan = arrange(style, bars);
      const { score } = plan;
      expect(
        score.notes.every(
          (n) =>
            n.tick >= 0 &&
            n.length > 0 &&
            n.tick + n.length <= score.beats * 480,
        ),
      ).toBe(true);
      expect(plan.symbols).toHaveLength(bars);
      const midi = midi10(score);
      expect(new DataView(midi.buffer).getUint32(18)).toBe(midi.length - 22);
      if (bars !== 1) continue;
      const { pcm, stems } = renderBuses(score, 48000, plan);
      expect(stems.size).toBe(tracks.length);
      expect(pcm.length).toBe(Math.round((48000 * 240) / score.bpm));
      const bound = new Float32Array(pcm.length);
      for (const stem of stems.values()) {
        expect(inspectPcm(stem).rms).toBeGreaterThan(0.0001);
        for (let i = 0; i < bound.length; i++) bound[i] += Math.abs(stem[i]);
      }
      expect(inspectPcm(bound).peak).toBeLessThan(0.921);
    }
  });
