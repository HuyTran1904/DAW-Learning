/** Deterministic inputs, wall and process times depend on host load. */
import { legacyDrum } from "../src/legacyDrum";
import { drum, kits } from "../src/drums10";
import { PcmCache } from "../src/pcm10";

function sample(label: string, render: (pad: number) => Float32Array) {
  const series: number[] = [];
  let bytes = 0;
  for (let pad = 0; pad < 12; pad++) bytes += render(pad).byteLength;
  const start = process.cpuUsage();
  for (let run = 0; run < 15; run++) {
    const t = performance.now();
    let total = 0;
    for (let pad = 0; pad < 12; pad++) total += render(pad).byteLength;
    if (total !== bytes) throw Error("Unexpected length");
    series.push(performance.now() - t);
  }
  const cpu = process.cpuUsage(start);
  series.sort((x, y) => x - y);
  console.log(
    JSON.stringify({
      label,
      bytes,
      medianMs: series[7],
      maxMs: series[14],
      cpuMs: (cpu.user + cpu.system) / 1000,
    }),
  );
}
const cache = new PcmCache();
const current = (pad: number) => drum(pad, 48000, kits.Pop, 100 / 127, 0);
sample("9.1 22050", (pad) => legacyDrum(pad));
sample("10.0 48000", current);
sample("10.0 cached", (pad) => cache.sample(String(pad), () => current(pad)));
