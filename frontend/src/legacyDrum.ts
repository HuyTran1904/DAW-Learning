/** Archived 9.1 pad DSP for local comparison only. */
export function legacyDrum(i: number, sr = 22050) {
  const d = new Float32Array(Math.floor(sr * 0.65));
  const freq = [55, 190, 850, 7200, 5900, 460, 40, 1040, 1350, 4300, 125, 660][
    i
  ];
  const decay = [9, 25, 22, 65, 10, 20, 7, 43, 37, 30, 12, 6][i];
  let seed = 45,
    prev = 0;
  for (let k = 0; k < d.length; k++) {
    const t = k / sr;
    seed = (seed * 16807) % 2147483647;
    const n = seed / 1073741824 - 1;
    const tone = Math.sin(
      2 * Math.PI * freq * t +
        (i === 0 || i === 10 ? 11 * (1 - Math.exp(-70 * t)) : 0),
    );
    const x = [
      tone,
      n + 0.4 * tone,
      n * (0.65 + 0.35 * Math.cos(t * 320)),
      n - prev,
      n - prev,
      tone + 0.25 * n,
      tone,
      tone + 0.5 * Math.sin(15500 * t),
      n + 0.6 * tone,
      n - prev,
      tone,
      tone + 0.4 * Math.sin(t * 10120),
    ][i];
    d[k] = 0.38 * x * Math.exp(-t * decay);
    prev = n;
  }
  return d;
}
