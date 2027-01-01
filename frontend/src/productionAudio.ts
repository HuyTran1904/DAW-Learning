import { render, type Playback } from "./audio";
import { arrangePiece, emptyPiece, tone } from "./foundationScore";
import type { Note } from "./models";
import { inspectPcm } from "./pcm10";

export const tracks = ["Kick", "Clap", "HiHat", "Bass", "Nền", "Dẫn"] as const;
export type Track = (typeof tracks)[number];
export type Section = {
  name: string;
  bars: number;
  from: number;
  shape: "full" | "thin" | "break" | "lift";
};
export const patchDefault = {
  wave: "Gốc",
  attack: 8,
  decay: 140,
  sustain: 55,
  release: 90,
  cutoff: 3200,
  resonance: 1,
  role: "Dẫn" as Track,
};
export function initMix(piece = emptyPiece()) {
  return {
    piece,
    swings: 0,
    nudge: 0,
    force: 84,
    fill: false,
    hats: 0,
    offbeat: false,
    omit: false,
    bassLength: 360,
    bassOct: 0,
    bassMode: "Gốc đã viết",
    space: false,
    motif: false,
    delayNote: 0,
    transpose: 0,
    alternate: false,
    sourceBar: 1,
    synth: { ...patchDefault },
    sections: [
      { name: "Mở", bars: 8, from: 1, shape: "thin" },
      { name: "Phát triển", bars: 16, from: 1, shape: "full" },
      { name: "Kết", bars: 8, from: 9, shape: "full" },
    ] as Section[],
    gain: tracks.map(() => 0),
    pan: tracks.map(() => 0),
    mono: false,
    echo: 0,
    master: 0,
    drive: 0,
    scope: 0,
    bassScope: 0,
  };
}
export type Mix = ReturnType<typeof initMix>;
export const bars = (m: Mix) => m.sections.reduce((n, s) => n + s.bars, 0);
export const lengthOf = (m: Mix) => (bars(m) * 240) / m.piece.bpm;
export type LayerNote = Note & { layer: Track };
export function triadRoot(m: Mix, bed: Note[]) {
  const classes = new Set(bed.map((n) => n.pitch % 12));
  if (classes.size !== 3 || bed.some((n) => n.tick !== 0)) return;
  for (let degree = 1; degree <= 7; degree++) {
    if (
      [0, 2, 4].every((offset) =>
        classes.has(tone(m.piece, degree + offset) % 12),
      )
    )
      return tone(m.piece, degree) - 24;
  }
}
export function events(m: Mix, i: number): LayerNote[] {
  const d = m.piece;
  const b = d.bars[i],
    repeat = m.motif && i >= m.sourceBar + 1 && i <= m.sourceBar + 2;
  const notes: LayerNote[] = [];
  function add(layer: Track, n: Note) {
    if (n.tick < 0 || n.tick >= 1920) return;
    const x = { ...n, layer };
    if (
      !notes.some(
        (y) => y.layer === layer && y.tick === n.tick && y.pitch === n.pitch,
      )
    )
      notes.push(x);
  }
  const data = arrangePiece(d, i, 1).notes;
  for (const n of data)
    if (n.track !== "Piano" && n.track !== "Bass") add(n.track, n);
  const affected = m.scope === 0 || (m.scope === 1 ? i < 8 : i >= 8);
  if (affected) {
    if (m.hats)
      for (let j = 0; j < 16; j += m.hats) {
        if (m.omit && j >= 8 && j < 12) continue;
        const tick =
          j * 120 +
          (m.hats <= 2 && (j / m.hats) % 2 === 1
            ? Math.round(m.swings * 1.2 * m.hats)
            : 0) +
          m.nudge;
        add("HiHat", {
          track: "HiHat",
          pitch: 42,
          velocity: j % 4 === 0 ? m.force : Math.max(1, m.force - 22),
          length: 90,
          tick: Math.max(0, tick),
        });
      }
    if (m.offbeat)
      add("Kick", {
        track: "Kick",
        pitch: 36,
        tick: 840,
        length: 200,
        velocity: m.force,
      });
    if (m.fill && i % 8 === 7)
      for (const tick of [1560, 1680, 1800])
        add("Clap", {
          track: "Clap",
          pitch: 39,
          tick,
          length: 100,
          velocity: m.force,
        });
  }
  const bed = arrangePiece(d, i, 1, "chords").notes;
  for (const n of bed) add("Nền", n);
  if (m.alternate && i % 2 === 1 && b.harmony && !b.clip) {
    for (let n = notes.length - 1; n >= 0; n--)
      if (notes[n].layer === "Nền") notes.splice(n, 1);
    for (const gap of [0, 2, 4])
      add("Nền", {
        track: "Piano",
        tick: 0,
        length: 1800,
        pitch: tone(d, ((b.harmony + 2) % 7) + 1 + gap) - 12,
        velocity: 44,
      });
  }
  const sounding = notes.filter((n) => n.layer === "Nền");
  const bassScope = m.bassScope ?? m.scope;
  const applyBass = bassScope === 0 || (bassScope === 1 ? i < 8 : i >= 8);
  const pitch =
    m.bassMode === "Bám gốc"
      ? triadRoot(m, sounding)
      : Math.min(...sounding.map((n) => n.pitch)) - 12;
  let low = data.filter((n) => n.track === "Bass");
  if (
    applyBass &&
    m.bassMode !== "Gốc đã viết" &&
    pitch !== undefined &&
    sounding.length
  ) {
    low = [0, 960].map((tick) => ({
      tick,
      track: "Bass",
      pitch,
      velocity: 56,
      length: 360,
    }));
  }
  for (const n of low) {
    if (applyBass && m.space && n.tick >= 960) continue;
    add(
      "Bass",
      applyBass
        ? { ...n, length: m.bassLength, pitch: n.pitch + 12 * m.bassOct }
        : n,
    );
  }
  const line = arrangePiece(d, repeat ? i - 2 : i, 1, "melody").notes;
  for (const n of line) {
    const tick = Math.min(1919, n.tick + (repeat ? m.delayNote : 0));
    add("Dẫn", {
      ...n,
      tick,
      length: Math.min(1920 - tick, n.length),
      pitch: n.pitch + (repeat ? m.transpose : 0),
    });
  }
  return notes.sort((a, b) => a.tick - b.tick);
}

export function mapOf(m: Mix) {
  return m.sections.flatMap((s) =>
    Array.from({ length: s.bars }, (_, j) => ({
      index: (s.from + j - 1) % 16,
      shape: s.shape,
    })),
  );
}

export function sequence(m: Mix, start: number, count: number, linear = false) {
  const order = linear
    ? Array.from({ length: 16 }, (_, index) => ({ index, shape: "full" }))
    : mapOf(m);
  return order.slice(start, start + count).flatMap(({ index, shape }, j) => {
    if (shape === "break") return [];
    const group = events(m, index);
    if (shape === "lift")
      for (let t = 0; t < 1920; t += 240)
        if (!group.some((n) => n.layer === "HiHat" && n.tick === t))
          group.push({
            track: "HiHat",
            layer: "HiHat",
            pitch: 42,
            tick: t,
            length: 90,
            velocity: 64,
          });
    return group
      .filter(
        (n) => shape !== "thin" || !["HiHat", "Clap", "Nền"].includes(n.layer),
      )
      .map((n) => ({ ...n, tick: j * 1920 + n.tick }));
  });
}

// Band-limited additive oscillator through a resonant two-pole low pass.
function synth(notes: Note[], m: Mix, rate: number, frames: number) {
  const out = new Float32Array(frames),
    s = m.synth;
  const w = (2 * Math.PI * Math.min(s.cutoff, rate * 0.44)) / rate,
    c = Math.cos(w),
    alpha = Math.sin(w) / (2 * s.resonance);
  const b = (1 - c) / 2 / (1 + alpha),
    a1 = (-2 * c) / (1 + alpha),
    a2 = (1 - alpha) / (1 + alpha);
  const samples = (rate * 60) / m.piece.bpm / 480;
  for (const n of notes) {
    const f = 440 * Math.pow(2, (n.pitch - 69) / 12),
      start = Math.round(n.tick * samples),
      hold = (n.length * samples) / rate;
    const harmonics = Math.min(12, Math.floor((rate * 0.45) / f));
    const env = (t: number) =>
      Math.min(1, t / Math.max(0.001, s.attack / 1000)) *
      (1 -
        (1 - s.sustain / 100) *
          Math.min(
            1,
            Math.max(0, t - s.attack / 1000) / Math.max(0.001, s.decay / 1000),
          ));
    const last = env(hold);
    for (
      let j = 0;
      j < (hold + s.release / 1000) * rate && j + start < frames;
      j++
    ) {
      const t = j / rate,
        phi = 2 * Math.PI * f * t;
      let y = Math.sin(phi);
      if (s.wave !== "Sin")
        for (let h = 2; h <= harmonics; h++)
          if (s.wave === "Răng cưa" || h % 2) y += Math.sin(h * phi) / h;
      const amp =
        t <= hold
          ? env(t)
          : last * Math.max(0, 1 - ((t - hold) * 1000) / s.release);
      out[j + start] += (y * amp * n.velocity) / 650;
    }
  }
  let z1 = 0,
    z2 = 0;
  for (let i = 0; i < frames; i++) {
    const x = out[i],
      y = b * x + z1;
    z1 = 2 * b * x - a1 * y + z2;
    z2 = b * x - a2 * y;
    out[i] = y;
  }
  return out;
}

export type AudioPair = { channels: Float32Array[]; rate: number };
export function mixdown(
  m: Mix,
  start = 0,
  count = bars(m),
  solo = "Tất cả",
  linear = false,
  rate = 44100,
): AudioPair {
  const notes = sequence(m, start, count, linear);
  const frames = Math.round((count * 240 * rate) / m.piece.bpm);
  if (frames < 1 || frames > rate * 300)
    throw Error("Chọn đoạn từ một ô tới năm phút.");
  const l = new Float32Array(frames),
    r = new Float32Array(frames);
  tracks.forEach((layer, i) => {
    if (
      solo !== "Tất cả" &&
      layer !== solo &&
      !(solo === "Kick + bass" && (i === 0 || i === 3))
    )
      return;
    const part = notes.filter((n) => n.layer === layer);
    if (!part.length) return;
    const score: Playback = {
      ppq: 480,
      unit: 4,
      bpm: m.piece.bpm,
      beats: count * 4,
      notes: part,
    };
    const src =
      m.synth.role === layer && m.synth.wave !== "Gốc"
        ? synth(part, m, rate, frames)
        : render(score, rate);
    const g = 10 ** (m.gain[i] / 20),
      p = m.pan[i] / 100;
    const left = g * Math.sqrt((1 - p) / 2),
      right = g * Math.sqrt((1 + p) / 2);
    const delay = Math.round(rate * 0.174);
    for (let j = 0; j < frames; j++) {
      if (layer === "Dẫn" && j >= delay)
        src[j] += (src[j - delay] * m.echo) / 100;
      l[j] += src[j] * left;
      r[j] += src[j] * right;
    }
  });
  return master({ channels: [l, r], rate }, m);
}

export function master(input: AudioPair, m: Mix): AudioPair {
  const channels = input.channels.map((c) => c.slice()),
    scale = 10 ** (m.master / 20);
  let peak = 0;
  for (let j = 0; j < channels[0].length; j++) {
    const avg = (channels[0][j] + (channels[1]?.[j] ?? channels[0][j])) / 2;
    for (const c of channels) {
      const x = m.mono ? avg : c[j];
      const v = (m.drive ? Math.tanh(x * (1 + m.drive / 10)) : x) * scale;
      c[j] = v;
      peak = Math.max(peak, Math.abs(v));
    }
  }
  if (peak > 0.95)
    for (const c of channels)
      for (let j = 0; j < c.length; j++) c[j] *= 0.95 / peak;
  return { channels, rate: input.rate };
}
export function monitor(a: AudioPair) {
  const levels = a.channels.map(inspectPcm);
  const gain = Math.min(
    0.7 / Math.max(0.00001, ...levels.map((x) => x.peak)),
    0.045 / Math.max(0.00001, ...levels.map((x) => x.rms)),
    4,
  );
  return a.channels.map((c) =>
    c.map((x, i) => x * gain * Math.min(1, i / 128, (c.length - 1 - i) / 128)),
  );
}
