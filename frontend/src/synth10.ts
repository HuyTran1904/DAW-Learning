import { hzFor } from "./voices10";

export const shapes = [
  "Sine",
  "Triangle",
  "Saw",
  "Square",
  "Pulse",
  "Noise",
  "FM",
] as const;
export type Shape = (typeof shapes)[number];
export type Patch = {
  shape: Shape;
  attack: number;
  decay: number;
  sustain: number;
  release: number;
  cutoff: number;
  resonance: number;
  lfo: number;
  depth: number;
  width: number;
  detune: number;
};
const base: Patch = {
  shape: "Saw",
  attack: 0.01,
  decay: 0.3,
  sustain: 0.4,
  release: 0.2,
  cutoff: 3600,
  resonance: 0.8,
  lfo: 4,
  depth: 0.05,
  width: 0.54,
  detune: 6,
};
export const patches: Record<string, Patch> = {
  "Warm Pad": {
    ...base,
    attack: 0.32,
    sustain: 0.73,
    release: 0.55,
    cutoff: 1500,
    detune: 9,
  },
  "Ambient Pad": {
    ...base,
    attack: 0.49,
    sustain: 0.8,
    release: 0.69,
    shape: "Triangle",
    lfo: 0.68,
    width: 0.94,
    depth: 0.49,
  },
  Lead: {
    ...base,
    shape: "Pulse",
    attack: 0.024,
    sustain: 0.77,
    cutoff: 4800,
    resonance: 1.4,
  },
  Pluck: {
    ...base,
    sustain: 0.016,
    attack: 0.002,
    decay: 0.34,
    resonance: 1.9,
  },
  "Arp · từng nốt": {
    ...base,
    shape: "Square",
    decay: 0.14,
    sustain: 0,
    release: 0.08,
    cutoff: 5100,
  },
  Strings: {
    ...base,
    attack: 0.18,
    sustain: 0.87,
    detune: 12,
    cutoff: 2950,
    width: 0.85,
  },
  "Acoustic Guitar": {
    ...base,
    shape: "Triangle",
    attack: 0.003,
    decay: 1.2,
    sustain: 0.08,
    detune: 2,
    cutoff: 4200,
    resonance: 1.8,
  },
  "Clean Electric Guitar": {
    ...base,
    shape: "Pulse",
    attack: 0.005,
    decay: 1.46,
    sustain: 0.16,
    cutoff: 2100,
  },
  "Muted Guitar": {
    ...base,
    shape: "Pulse",
    attack: 0.001,
    decay: 0.15,
    sustain: 0,
    cutoff: 1650,
    resonance: 2.4,
  },
  Brass: {
    ...base,
    attack: 0.063,
    decay: 0.25,
    sustain: 0.72,
    cutoff: 2050,
    detune: 4,
    resonance: 1.6,
  },
  Woodwind: {
    ...base,
    shape: "Square",
    attack: 0.075,
    sustain: 0.66,
    cutoff: 1080,
    width: 0.14,
    detune: 1,
  },
  Bells: {
    ...base,
    shape: "FM",
    attack: 0.002,
    decay: 1.42,
    sustain: 0.08,
    cutoff: 8500,
    detune: 4,
  },
  Marimba: {
    ...base,
    shape: "Sine",
    attack: 0.003,
    decay: 0.37,
    sustain: 0,
    cutoff: 2700,
    detune: 0,
  },
  Air: {
    ...base,
    shape: "Noise",
    attack: 0.38,
    sustain: 0.6,
    cutoff: 1420,
    resonance: 2.2,
    lfo: 1.4,
    depth: 0.65,
  },
};

// Two unison voices with band-limited periodic tables. Frequency bound
// includes the detuned oscillator. Noise and FM take separate paths.
export function synth(patch: Patch, midi: number, rate: number, seconds = 2) {
  const p = patch,
    tau = 2 * Math.PI,
    f = hzFor(midi);
  const n = Math.round(rate * seconds);
  const data = [new Float32Array(n), new Float32Array(n)];
  const count = Math.max(
    1,
    Math.min(64, Math.floor((0.44 * rate) / (f * 2 ** (p.detune / 1200)))),
  );
  const lut = new Float32Array(2048);
  if (p.shape !== "FM" && p.shape !== "Noise") {
    for (let k = 1; k <= count; k++) {
      const a =
        p.shape === "Sine"
          ? Number(k === 1)
          : p.shape === "Triangle"
            ? k % 2
              ? Math.sin((k * Math.PI) / 2) / (k * k)
              : 0
            : p.shape === "Square"
              ? k % 2
                ? 1 / k
                : 0
              : p.shape === "Pulse"
                ? Math.sin(0.28 * k * Math.PI) / k
                : 1 / k;
      if (a)
        for (let i = 0; i < lut.length; i++)
          lut[i] += a * Math.sin((tau * k * i) / lut.length);
    }
  }
  const w = (tau * Math.min(rate * 0.44, p.cutoff)) / rate;
  const cos = Math.cos(w),
    alpha = Math.sin(w) / (2 * p.resonance);
  const b = (1 - cos) / 2 / (1 + alpha),
    a1 = (-2 * cos) / (1 + alpha),
    a2 = (1 - alpha) / (1 + alpha);
  for (let side = 0; side < 2; side++) {
    const freq = f * 2 ** (((side ? 1 : -1) * p.detune) / 1200);
    let x1 = 0,
      x2 = 0,
      y1 = 0,
      y2 = 0,
      seed = 92 + side;
    for (let i = 0; i < n; i++) {
      const t = i / rate,
        phase = t * freq;
      const u = (phase % 1) * lut.length,
        index = Math.floor(u);
      let x =
        lut[index] + (lut[(index + 1) % lut.length] - lut[index]) * (u - index);
      if (p.shape === "FM")
        x = Math.sin(
          tau * phase +
            Math.min(1.8, count / 6) *
              Math.exp(-3 * t) *
              Math.sin(2.41 * tau * phase),
        );
      if (p.shape === "Noise") {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        x = seed / 2147483648 - 1;
      }
      const y = b * (x + 2 * x1 + x2) - a1 * y1 - a2 * y2;
      x2 = x1;
      x1 = x;
      y2 = y1;
      y1 = y;
      const ads =
        t < p.attack
          ? t / p.attack
          : 1 - (1 - p.sustain) * Math.min(1, (t - p.attack) / p.decay);
      const amp =
        ads *
        Math.min(1, (n - 1 - i) / rate / p.release) *
        (1 - p.depth * 0.5 * (1 - Math.cos(tau * p.lfo * t)));
      data[side][i] = 0.19 * y * amp;
    }
  }
  let peak = 0;
  for (let i = 0; i < n; i++) {
    const mid = (data[0][i] + data[1][i]) / 2,
      side = (p.width * (data[0][i] - data[1][i])) / 2;
    data[0][i] = mid + side;
    data[1][i] = mid - side;
    peak = Math.max(peak, Math.abs(mid + side), Math.abs(mid - side));
  }
  if (peak > 0.92)
    for (const ch of data) for (let i = 0; i < n; i++) ch[i] *= 0.92 / peak;
  return data;
}
