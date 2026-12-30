import { inspectPcm } from "./pcm10";
import type { WaveProof } from "./models";

export type Track = {
  url: string;
  proof: WaveProof;
  buffer: AudioBuffer;
  shape: string;
};
export const db = (linear: number) =>
  linear > 0 ? 20 * Math.log10(linear) : null;
export function levelText(value: number) {
  const d = db(value);
  return d === null ? "im lặng" : d.toFixed(2) + " dBFS";
}
export function region(
  pcm: Float32Array[],
  rate: number,
  from: number,
  length: number,
) {
  const a = Math.round(from * rate),
    samples = Math.round(length * rate);
  if (
    a < 0 ||
    !pcm.length ||
    samples < rate * 0.25 ||
    pcm.some((c) => a + samples > c.length)
  )
    return;
  const stats = pcm.map((c) => inspectPcm(c.subarray(a, a + samples)));
  return {
    peak: Math.max(...stats.map((s) => s.peak)),
    rms: Math.sqrt(stats.reduce((n, x) => n + x.rms ** 2, 0) / stats.length),
  };
}
export function match(a?: number, b?: number) {
  if (!a || !b || !Number.isFinite(a + b) || Math.min(a, b) < 1e-5) return;
  return [Math.min(1, b / a), Math.min(1, a / b)];
}
export function channels(buffer: AudioBuffer) {
  return Array.from({ length: buffer.numberOfChannels }, (_, i) =>
    buffer.getChannelData(i),
  );
}
export async function decodeLocal(file: File, w: WaveProof) {
  if (w.rate > 96000 || w.seconds * w.rate * (w.channels ?? 2) > 24_000_000)
    throw Error(
      "Xuất lại ở 44,1 hoặc 48 kHz và rút vùng xuất trong FL Studio.",
    );
  const decoder = new OfflineAudioContext(1, 1, w.rate);
  const buffer = await decoder.decodeAudioData(await file.arrayBuffer());
  if (
    buffer.sampleRate !== w.rate ||
    buffer.numberOfChannels !== w.channels ||
    Math.abs(buffer.duration - w.seconds) > 1 / w.rate
  )
    throw Error("Phần giải mã khác số đo. Hãy xuất lại PCM.");
  return buffer;
}
export async function shape(buffer: AudioBuffer, signal: AbortSignal) {
  const pcm = channels(buffer),
    lines: string[] = [];
  const step = buffer.length / 560;
  for (let i = 0; i < 560; i++) {
    if (i % 140 === 0) {
      await new Promise((resolve) => setTimeout(resolve, 0));
      signal.throwIfAborted();
    }
    let peak = 0;
    for (const c of pcm)
      for (let j = Math.floor(i * step); j < Math.floor((i + 1) * step); j++)
        peak = Math.max(peak, Math.abs(c[j]));
    const h = Math.min(23, Math.round(peak * 23));
    lines.push("M" + i + " " + (24 - h) + "v" + 2 * h);
  }
  return lines.join("");
}
