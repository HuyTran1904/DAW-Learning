import { headroom } from "./pcm10";

// Relative partial amplitudes at forte. Damping increases with partial order.
type Voice = {
  partials: number[];
  attack: number;
  decay: number;
  release: number;
  stretch?: number;
  ratios?: number[];
  hammer?: number;
  vibrato?: number;
  drive?: number;
  drift?: number;
  held?: number;
};
export const keyboards: Record<string, Voice> = {
  "Grand Piano": {
    partials: [1, 0.52, 0.31, 0.21, 0.09, 0.065, 0.029, 0.035],
    attack: 0.0028,
    decay: 1.23,
    release: 0.063,
    stretch: 0.00015,
    hammer: 0.26,
  },
  "Upright Piano": {
    partials: [1, 0.75, 0.27, 0.19, 0.24, 0.15, 0.15],
    attack: 0.002,
    decay: 1.94,
    release: 0.055,
    stretch: 0.00048,
    hammer: 0.38,
    drift: 0.0012,
  },
  "Soft Piano": {
    partials: [1, 0.32, 0.11, 0.038, 0.02],
    attack: 0.007,
    decay: 1.46,
    release: 0.095,
    stretch: 0.00021,
    hammer: 0.09,
  },
  "Electric Piano": {
    partials: [1, 0.25, 0.19, 0.08, 0.26],
    ratios: [1, 2, 3, 4, 5.07],
    attack: 0.003,
    decay: 1.62,
    release: 0.062,
    drive: 1.28,
  },
  "Vintage Electric Piano": {
    partials: [1, 0.64, 0.13, 0.28, 0.14, 0.08],
    attack: 0.005,
    decay: 1.4,
    release: 0.079,
    vibrato: 4.9,
    drive: 1.56,
  },
  Organ: {
    partials: [1, 0.69, 0.44, 0.41, 0.15, 0.3, 0.04, 0.17],
    attack: 0.009,
    decay: 0,
    release: 0.022,
    hammer: 0.06,
    held: 0.84,
  },
  "Synth Keys": {
    partials: [1, 0.33, 0.31, 0.23, 0.18, 0.15, 0.12],
    attack: 0.013,
    decay: 3.1,
    release: 0.04,
    held: 0.37,
  },
  "Lo-fi Keys": {
    partials: [1, 0.45, 0.2, 0.085],
    attack: 0.01,
    decay: 2.2,
    release: 0.045,
    drift: 0.0029,
    drive: 1.76,
  },
  "Music Box": {
    partials: [1, 0.52, 0.24, 0.15],
    ratios: [1, 2.73, 5.41, 7.94],
    attack: 0.001,
    decay: 3.3,
    release: 0.101,
    hammer: 0.14,
  },
  Mallet: {
    partials: [1, 0.35, 0.12],
    ratios: [1, 3.94, 9.12],
    attack: 0.002,
    decay: 4.9,
    release: 0.039,
    hammer: 0.24,
  },
  "Sine · tín hiệu chuẩn": {
    partials: [1],
    attack: 0.004,
    decay: 0,
    release: 0.009,
  },
};
export const basses: Record<string, Voice> = {
  "Sub Bass": {
    partials: [1, 0.036],
    attack: 0.009,
    decay: 0.23,
    release: 0.035,
  },
  "808 Bass": {
    partials: [1, 0.13, 0.09],
    attack: 0.002,
    decay: 1.53,
    release: 0.06,
    drive: 1.45,
  },
  "Clean Electric Bass": {
    partials: [1, 0.43, 0.32, 0.11, 0.06, 0.05],
    attack: 0.006,
    decay: 1.35,
    release: 0.029,
    hammer: 0.07,
  },
  "Finger Bass": {
    partials: [1, 0.54, 0.16, 0.092, 0.041],
    attack: 0.005,
    decay: 1.7,
    release: 0.037,
    hammer: 0.18,
  },
  "Pick Bass": {
    partials: [1, 0.52, 0.34, 0.23, 0.16, 0.1, 0.08],
    attack: 0.001,
    decay: 1.85,
    release: 0.028,
    hammer: 0.42,
  },
  "Synth Bass": {
    partials: [1, 0.43, 0.36, 0.22, 0.18, 0.14, 0.13, 0.09],
    attack: 0.004,
    decay: 2.4,
    release: 0.036,
    held: 0.32,
  },
  "Pluck Bass": {
    partials: [1, 0.69, 0.2, 0.3, 0.12],
    attack: 0.0015,
    decay: 5.5,
    release: 0.021,
    hammer: 0.21,
  },
  "Reese Bass": {
    partials: [1, 0.38, 0.28, 0.24, 0.16, 0.11, 0.1, 0.07],
    attack: 0.012,
    decay: 0.42,
    release: 0.06,
    drift: 0.008,
    drive: 1.16,
  },
  "Warm R&B Bass": {
    partials: [1, 0.26, 0.14, 0.06],
    attack: 0.015,
    decay: 0.84,
    release: 0.051,
    drive: 1.2,
  },
  "Acoustic Bass": {
    partials: [1, 0.64, 0.3, 0.24, 0.095, 0.12],
    attack: 0.009,
    decay: 2.63,
    release: 0.04,
    hammer: 0.31,
    stretch: 0.00018,
  },
};
export const hzFor = (midi: number) => 440 * 2 ** ((midi - 69) / 12);
export function voice(
  spec: Voice,
  midi: number,
  velocity: number,
  frames: number,
  rate: number,
  options: {
    enhance?: boolean;
    from?: number;
    glide?: number;
    pedal?: boolean;
  } = {},
) {
  const data = new Float32Array(frames);
  const f = hzFor(midi);
  const power = Math.max(0, Math.min(1, velocity / 127));
  const held = spec.held || 0;
  const damping = spec.decay * (options.pedal ? 0.56 : 1);
  const attack = spec.attack * (1.34 - 0.48 * power);
  const release = Math.min(frames * 0.33, rate * spec.release);
  const tau = 2 * Math.PI;
  const diff = options.from !== undefined ? hzFor(options.from) - f : 0;
  const glide = options.glide || 0;
  const partials = spec.partials
    .map((weight, k) => {
      const ratio =
        spec.ratios?.[k] ??
        (k + 1) * Math.sqrt(1 + (spec.stretch || 0) * k * (k + 2));
      return {
        ratio,
        weight: weight * (k ? 0.2 + 0.8 * power ** 1.4 : 1),
        decay: Math.exp((-damping * (1 + k * 0.71)) / rate),
        amp: 1,
      };
    })
    .filter(({ ratio }) => Math.max(f, f + diff) * ratio < rate * 0.445);
  let seed = 41,
    smooth = 0;
  for (let i = 0; i < frames; i++) {
    const t = i / rate;
    const ramp = glide > 0 ? Math.min(t, glide) : 0;
    const angle =
      tau *
      (f * t + (glide > 0 ? diff * ramp * (1 - (0.5 * ramp) / glide) : 0));
    let x = 0;
    for (const p of partials) {
      x += p.weight * Math.sin(angle * p.ratio) * (held + (1 - held) * p.amp);
      p.amp *= p.decay;
    }
    if (spec.drift && 2 * f < rate * 0.44)
      x +=
        0.26 * Math.sin(2 * angle * (1 + spec.drift)) * Math.exp(-damping * t);
    if (spec.vibrato) x *= 0.9 + 0.1 * Math.cos(tau * spec.vibrato * t);
    if (spec.hammer && t < 0.06) {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      smooth += 0.37 * (seed / 2147483648 - 1 - smooth);
      x += spec.hammer * power * smooth * Math.exp(-114 * t);
    }
    if (spec.drive) x = Math.tanh(spec.drive * x) * 0.92;
    if (options.enhance && f < 140)
      x +=
        0.32 *
        (Math.sin(2 * angle) + 0.5 * Math.sin(3 * angle)) *
        Math.exp(-damping * t);
    const shape = Math.min(1, t / attack, (frames - 1 - i) / release);
    data[i] = 0.25 * power * x * shape;
  }
  return headroom(data);
}
