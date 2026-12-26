import { legacyDrum } from "./legacyDrum";
import { drum, kits, padNames } from "./drums10";
import { hzFor, voice, keyboards, basses } from "./voices10";
import { synth, type Patch } from "./synth10";
import { inspectPcm } from "./pcm10";

export type Clip = { rate: number; channels: Float32Array[] };
export type Demo = {
  group: "Trống" | "Phím" | "Bass" | "Synth";
  name: string;
  kit: string;
  pitch: number;
  velocity: number;
  pedal: boolean;
  enhance: boolean;
  glide: number;
  patch: Patch;
};
function legacyKey(
  midi: number,
  velocity: number,
  rate: number,
  piano: boolean,
) {
  const pcm = new Float32Array(2 * rate);
  for (let i = 0; i < pcm.length; i++) {
    const phase = (2 * Math.PI * i * hzFor(midi)) / rate;
    const envelope = Math.min(
      1,
      i / (rate * 0.005),
      (pcm.length - i) / (rate * 0.015),
    );
    pcm[i] =
      ((envelope * (Math.sin(phase) + 0.22 * Math.sin(phase * 2)) * velocity) /
        440) *
      (piano ? Math.exp((-2 * i) / rate) : 1);
  }
  return pcm;
}

export function comparison(d: Demo, rate = 48000): [Clip, Clip] {
  if (d.group === "Trống") {
    const index = padNames.indexOf(d.name);
    const old = legacyDrum(index);
    return [
      { rate: 22050, channels: [old] },
      { rate, channels: [drum(index, rate, kits[d.kit], d.velocity / 127)] },
    ];
  }
  const piano = d.group === "Phím";
  if (d.group === "Synth")
    return [
      {
        rate,
        channels: [
          voice(
            keyboards["Sine · tín hiệu chuẩn"],
            d.pitch,
            100,
            2 * rate,
            rate,
          ),
        ],
      },
      { rate, channels: synth(d.patch, d.pitch, rate) },
    ];
  return [
    { rate, channels: [legacyKey(d.pitch, d.velocity, rate, piano)] },
    {
      rate,
      channels: [
        voice(
          (piano ? keyboards : basses)[d.name],
          d.pitch,
          d.velocity,
          rate * 2,
          rate,
          {
            pedal: piano && d.pedal,
            enhance: !piano && d.enhance,
            from: d.pitch - 5,
            glide: piano ? 0 : d.glide,
          },
        ),
      ],
    },
  ];
}

export function matchGain(a: Clip, b: Clip) {
  const power = (clip: Clip) =>
    clip.channels.reduce(
      (sum, c) => sum + (inspectPcm(c).rms ** 2 * c.length) / clip.rate,
      0,
    ) / clip.channels.length;
  const x = power(a),
    y = power(b);
  if (!(x > 0 && y > 0)) return [1, 1];
  return [Math.min(1, Math.sqrt(y / x)), Math.min(1, Math.sqrt(x / y))];
}

export function monoClip(clip: Clip) {
  if (clip.channels.length === 1) return clip;
  const [l, r] = clip.channels;
  return { rate: clip.rate, channels: [l.map((v, i) => (v + r[i]) / 2)] };
}
