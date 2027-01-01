import { expect, test } from "vitest";
import {
  bars,
  events,
  initMix,
  lengthOf,
  mapOf,
  mixdown,
  monitor,
  sequence,
} from "./productionAudio";
import { emptyPiece, arrangePiece } from "./foundationScore";
import { inspectPcm } from "./pcm10";

function fixture() {
  const m = initMix();
  for (const b of m.piece.bars) {
    b.kick = 5;
    b.clap = 10;
    b.bass = [1, 0, 2, 0];
    b.melody = [3, 0, 0, 1];
    b.harmony = 1;
  }
  return m;
}
test("T04 exact duplicate in same layer once, other layer preserved", () => {
  const p = emptyPiece(),
    b = p.bars[0];
  b.harmony = 1;
  b.clip = {
    layer: "voicing",
    notes: [{ track: "Piano", pitch: 48, tick: 0, length: 345, velocity: 71 }],
  };
  expect(
    arrangePiece(p)
      .notes.filter((x) => x.pitch === 48)
      .map((x) => x.length),
  ).toEqual([345]);
  b.clip.layer = "line";
  expect(arrangePiece(p).notes.filter((x) => x.pitch === 48)).toHaveLength(2);
});
test("T09 T10 sections, groove, beat duration, overlap and alternate bed", () => {
  const m = fixture();
  expect(lengthOf(m)).toBe(76.8);
  expect(bars(m)).toBe(32);
  const original = structuredClone(m.piece);
  m.hats = 2;
  m.swings = 25;
  m.bassLength = 900;
  m.fill = true;
  const seq = sequence(m, 0, 8, true);
  expect(seq.filter((n) => n.layer === "HiHat")).toHaveLength(64);
  expect(seq.filter((n) => n.layer === "HiHat")[1].tick).toBe(300);
  expect(
    seq.filter((n) => n.layer === "Bass").every((n) => n.length === 900),
  ).toBe(true);
  expect(seq.at(-1)!.tick).toBeLessThan(8 * 1920);
  m.piece.bpm = 120;
  expect(mixdown(m, 0, 8, "Kick", true, 24000).channels[0]).toHaveLength(
    16 * 24000,
  );
  expect(m.piece.bars).toEqual(original.bars);
  const line = events(m, 1).filter((n) => n.layer === "Dẫn");
  m.alternate = true;
  expect(events(m, 1).filter((n) => n.layer === "Dẫn")).toEqual(line);
  m.sections[0].shape = "break";
  expect(sequence(m, 0, 8)).toEqual([]);
  expect(mapOf(m)[8].index).toBe(0);
});
test("T10 ADSR resonance, level ceiling, pan and mono", () => {
  const m = fixture();
  m.synth.wave = "Sin";
  m.pan[5] = -100;
  const a = mixdown(m, 0, 1, "Dẫn", true, 24000);
  expect(inspectPcm(a.channels[1]).peak).toBe(0);
  m.synth.attack = 300;
  m.synth.resonance = 6;
  const b = mixdown(m, 0, 1, "Dẫn", true, 24000);
  expect(inspectPcm(b.channels[0]).rms).not.toBe(inspectPcm(a.channels[0]).rms);
  expect(inspectPcm(monitor(b)[0]).peak).toBeLessThanOrEqual(0.701);
  m.mono = true;
  const c = mixdown(m, 0, 1, "Dẫn", true, 24000);
  expect(c.channels[0].every((x, i) => x === c.channels[1][i])).toBe(true);
});

import {
  markers,
  problems,
  safeField,
  type ProductionData,
} from "./productionDelivery";
import { pcmWave } from "./pcm10";
import { packFiles } from "./share17";

test("T09 T12 immutable markers and brief reject copied mono, wrong rate, depth and duration", () => {
  const d: ProductionData = {
    source: 0,
    step: 7,
    mix: fixture(),
    text: { width: "Stereo" },
    marks: [1, 9],
    unit: "Ô",
    rate: 44100,
    check: {
      proof: {
        slot: "A",
        digest: "a".repeat(64),
        seconds: 76.8,
        rate: 44100,
        peak: 0.3,
        channels: 2,
        subtype: "PCM_24",
      },
      duplicate: true,
      quiet: 0,
      stems: {},
    },
  };
  expect(markers(d)).toEqual([0, 19.2]);
  d.mix.piece.bpm = 120;
  expect(markers(d)).toEqual([0, 16]);
  expect(problems(d)[0]).toContain("hai kênh");
  d.check!.duplicate = false;
  expect(problems(d)).toEqual([]);
  d.bits = 16;
  d.text.min = "90";
  expect(problems(d)).toHaveLength(2);
  d.bits = 24;
  d.rate = 48000;
  expect(problems(d)).toHaveLength(2);
  d.unit = "Giây";
  d.marks = [0, 80];
  expect(problems(d)).toHaveLength(3);
  const data = new DataView(pcmWave([Float32Array.of(-1, 0, 1)], 44100, 16));
  expect(data.getUint16(34, true)).toBe(16);
  expect(data.getInt16(44, true)).toBe(-32768);
  expect(data.getInt16(48, true)).toBe(32767);
});
test("T15 reject private data and path names at the ZIP boundary", () => {
  for (const x of [
    "C:/private",
    "x@example.org",
    "api_key=abc",
    "secret".repeat(10),
    "https://example.org",
    "/home/music",
  ])
    expect(safeField(x)).toBe(false);
  expect(safeField("Tôi tự thu và phối")).toBe(true);
  expect(() => packFiles([["../music.wav", new ArrayBuffer(0)]])).toThrow();
});

test("T10 keep sixteen hats at maximal swing and infer root from inversion", () => {
  const m = fixture();
  m.hats = 1;
  m.swings = 50;
  expect(events(m, 0).filter((n) => n.layer === "HiHat")).toHaveLength(16);
  const b = m.piece.bars[0];
  b.harmony = 0;
  b.clip = {
    layer: "voicing",
    notes: [52, 55, 60].map((pitch) => ({
      pitch,
      track: "Piano",
      length: 1800,
      tick: 0,
      velocity: 65,
    })),
  };
  m.bassMode = "Bám gốc";
  expect(
    events(m, 0)
      .filter((n) => n.layer === "Bass")
      .map((n) => n.pitch),
  ).toEqual([36, 36]);
  m.bassMode = "Bám đáy";
  expect(
    events(m, 0)
      .filter((n) => n.layer === "Bass")
      .map((n) => n.pitch),
  ).toEqual([40, 40]);
  m.bassMode = "Bám gốc";
  b.clip.notes.pop();
  expect(
    events(m, 0)
      .filter((n) => n.layer === "Bass")
      .map((n) => n.pitch),
  ).toEqual([36, 38]);
});
