import { headroom } from "./pcm10";

export const variants = {
  kick: [
    "Acoustic",
    "Electronic",
    "Deep",
    "Punch",
    "Soft",
    "Trap",
    "House",
    "Lo-fi",
  ],
  snare: ["Acoustic", "Tight", "Electronic", "Trap", "Rimshot", "Soft"],
  clap: ["Layer", "Tight", "Wide", "Electronic", "Soft"],
  hat: ["Closed", "Open", "Pedal", "Short", "Long"],
  accent: [
    "Perc",
    "Crash",
    "Ride",
    "Tambourine",
    "Cowbell",
    "Cymbal",
    "Conga",
    "Bongo",
  ],
} as const;

export type Kit = readonly [number, number, number, number, number, number];
// Kick, snare, clap, short hat, open hat, accent.
export const kits: Record<string, Kit> = {
  Pop: [3, 1, 0, 0, 1, 0],
  "V-Pop": [4, 0, 2, 3, 1, 3],
  "R&B": [2, 5, 4, 2, 4, 6],
  "Neo-Soul": [4, 4, 4, 2, 1, 2],
  Trap: [5, 3, 1, 3, 4, 4],
  "Hip-Hop": [3, 4, 0, 3, 1, 7],
  "Boom Bap": [0, 0, 1, 0, 1, 6],
  "Lo-fi": [7, 5, 4, 2, 4, 7],
  House: [6, 2, 2, 0, 4, 5],
  EDM: [1, 2, 3, 3, 4, 1],
  Acoustic: [0, 0, 0, 2, 1, 2],
  Ballad: [4, 5, 2, 0, 4, 3],
};
export const padNames = [
  "Kick",
  "Snare",
  "Clap",
  "Hat kín",
  "Hat mở",
  "Perc",
  "Sub",
  "Rim",
  "Snap",
  "Shaker",
  "Tom",
  "Bell",
];

export function drum(
  index: number,
  rate: number,
  kit: Kit = kits.Pop,
  velocity = 1,
  round = 0,
) {
  const [kick, snare, clap, closed, open, accent] = kit;
  const hat = index === 3 ? closed : open;
  const amp = Math.min(1, Math.max(0, velocity));
  const tail = [
    0.84,
    0.56,
    0.5,
    0.18,
    hat === 4 ? 1.18 : 0.75,
    [0.28, 1.8, 1.5, 0.42, 0.48, 1.15, 0.52, 0.34][accent],
    0.94,
    0.23,
    0.23,
    0.3,
    0.75,
    0.97,
  ][index];
  const pcm = new Float32Array(Math.round(rate * tail));
  let seed = 1879 + round * 113 + index * 211,
    low = 0,
    mid = 0,
    high = 0;
  const tau = 2 * Math.PI;
  const lp = (hz: number) => 1 - Math.exp((-tau * hz) / rate);
  const smooth = lp(680),
    presence = lp(3900),
    bright = lp(7500 + 3600 * amp);
  const kickBase = [65, 52, 44, 57, 61, 47, 54, 62][kick];
  const sweep = [94, 149, 72, 170, 63, 121, 142, 84][kick] * (0.6 + 0.4 * amp);
  const decay = [12, 10, 7, 14, 12, 6, 9, 16][kick];
  const snareBody = [182, 248, 201, 285, 330, 169][snare];
  const snareTail = [18, 32, 14, 24, 38, 21][snare];
  for (let i = 0; i < pcm.length - 1; i++) {
    const t = i / rate;
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const noise = seed / 2147483648 - 1;
    low += smooth * (noise - low);
    mid += presence * (noise - mid);
    high += bright * (noise - high);
    const wire = high - low,
      air = high - mid;
    const sin = (hz: number) => Math.sin(tau * hz * t);
    const env = (speed: number) => Math.exp(-speed * t);
    const drumHead = (base: number, range: number, speed: number) =>
      Math.sin(tau * (base * t + (range * (1 - env(speed))) / speed));
    let x = 0;
    switch (index) {
      case 0:
        x =
          drumHead(kickBase, sweep, 45 + 15 * amp) * env(decay) +
          amp * (kick === 4 ? 0.11 : 0.48) * wire * env(300) +
          0.13 * drumHead(kickBase * 2.02, sweep * 2, 50) * env(31);
        if (kick === 7) x = Math.tanh(x * 1.9) * 0.75;
        break;
      case 1:
        x =
          (0.7 * drumHead(snareBody, 48, 110) + 0.3 * sin(snareBody * 1.64)) *
            env(snareTail * 1.75) +
          wire * (0.4 + amp * 0.72) * env(snareTail);
        if (snare === 4) x += 0.55 * sin(1050) * env(99);
        break;
      case 2: {
        const gap = [0.011, 0.006, 0.016, 0.008, 0.013][clap];
        const burst = t < 3 * gap ? Math.exp(-(t % gap) * 290) : 0;
        x =
          (mid - low) *
            ((clap === 4 ? 0.8 : 1.5) * burst + 0.85 * env(18 + clap * 2)) +
          air * amp * 0.42 * env(32);
        break;
      }
      case 3:
      case 4: {
        const metal =
          sin(6131) * sin(3197) + sin(7823) * sin(2171) + sin(5371) * sin(1171);
        x =
          (air * 1.15 + metal * (0.07 + amp * 0.065)) *
          env([47, 9, 69, 85, 5][hat]);
        if (hat === 2) x += wire * env(132) * 0.48;
        break;
      }
      case 5:
        if (accent === 0)
          x = (sin(474) + sin(1210) * 0.35 + wire * 0.45) * env(27);
        else if (accent === 7 || accent === 6) {
          const root = accent === 6 ? 206 : 350;
          x =
            (drumHead(root, 87, 83) + 0.46 * sin(root * 1.59)) *
              env(accent === 6 ? 17 : 28) +
            wire * env(145);
        } else if (accent === 4)
          x = (sin(540) + 0.7 * sin(815) + 0.23 * sin(1617)) * env(14);
        else if (accent === 3)
          x =
            (air + 0.18 * sin(4489) * sin(2407)) *
            (0.7 + 0.3 * sin(109)) *
            env(14);
        else {
          const bell = accent === 2 ? 0.46 : 0.1;
          x =
            (bell * sin(2761) +
              0.12 * sin(6221) * sin(3727) +
              air * (accent === 1 ? 1.5 : 0.92)) *
            (1 - env(480)) *
            env(accent === 5 ? 6 : 3.8);
        }
        break;
      case 6:
        x = drumHead(44, 14, 39) * env(5.5) + 0.16 * sin(88) * env(11);
        break;
      case 7:
        x =
          (sin(815) + 0.52 * sin(1451) + 0.34 * sin(2327)) * env(58) +
          wire * env(290);
        break;
      case 8:
        x =
          1.2 * wire * env(83) +
          0.55 * sin(1512) * env(96) +
          (t > 0.009 ? 0.68 * mid * Math.exp(-65 * (t - 0.009)) : 0);
        break;
      case 9:
        x =
          (air + 0.35 * wire) *
          (1 - env(80)) *
          env(23) *
          (0.76 + 0.24 * sin(82));
        break;
      case 10:
        x =
          drumHead(117, 64, 31) * env(9) +
          0.32 * sin(187) * env(15) +
          wire * env(126);
        break;
      case 11:
        x =
          sin(660) * env(5) +
          0.48 * sin(1793) * env(8) +
          amp * 0.37 * sin(3511) * env(14);
        break;
    }
    const edge = Math.min(
      1,
      (t + 1 / rate) * 4200,
      (pcm.length - 1 - i) / (rate * 0.009),
    );
    pcm[i] = 0.38 * amp * x * edge;
  }
  return headroom(pcm);
}
