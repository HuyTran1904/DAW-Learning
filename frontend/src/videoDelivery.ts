import {
  bounce,
  checkedAudio,
  renderFile,
  safeField,
  type ProductionData,
} from "./productionDelivery";
import { mediaKey, readMedia } from "./productionMedia";
import { packFiles } from "./share17";
import type { AudioPair } from "./productionAudio";
import type { WaveProof } from "./models";
import { pcmWave } from "./pcm10";
import { localProof } from "./localWave17";
export type Brief = {
  long: number;
  short: number;
  rate: number;
  bits: number;
  tolerance: number;
  channels: number;
};
export const standard: Brief = {
  long: 30,
  short: 15,
  rate: 48000,
  bits: 24,
  tolerance: 50,
  channels: 2,
};
export function specs(
  p: WaveProof,
  frames: number,
  duplicate: boolean,
  seconds: number,
  b: Brief,
) {
  const issues: string[] = [];
  const delta = frames - Math.round(seconds * p.rate);
  if (Math.abs(delta) * 1000 > b.tolerance * p.rate)
    issues.push(
      (delta > 0 ? "Dư " : "Thiếu ") +
        Math.abs(delta) +
        " khung kể cả đuôi âm.",
    );
  if (p.rate !== b.rate) issues.push("Xuất lại ở " + b.rate + " Hz.");
  if (p.subtype !== "PCM_" + b.bits) issues.push("Cần PCM " + b.bits + " bit.");
  if (p.channels !== b.channels || duplicate)
    issues.push(b.channels === 2 ? "Cần hai kênh khác nhau." : "Cần mono.");
  if (!p.peak || p.peak >= 1)
    issues.push(!p.peak ? "Tệp im." : "Đỉnh chạm toàn thang.");
  return issues;
}
export async function checkVideo(
  file: File,
  d: ProductionData,
  seconds: number,
  b: Brief,
) {
  const { proof, duplicated, audio } = await readMedia(file);
  const frames = audio.channels[0].length;
  const issues = specs(proof, frames, duplicated, seconds, b);
  const expected = await localProof(await renderFile(d), "A");
  if (mediaKey(expected) !== mediaKey(proof))
    issues.unshift(
      "Không trùng bản vừa dựng. Xuất lại hoặc chọn làm nguồn mới.",
    );
  return { frames, issues, proof };
}
export function sequencePair(a: AudioPair, b: AudioPair) {
  if (a.rate !== b.rate || a.channels.length !== b.channels.length)
    throw Error("Khác định dạng. Nghe riêng từng bản.");
  return {
    rate: a.rate,
    channels: a.channels.map((x, i) => {
      const out = new Float32Array(x.length + b.channels[i].length);
      out.set(x);
      out.set(b.channels[i], x.length);
      return out;
    }),
  };
}
export async function videoPair(data: ProductionData[]) {
  return sequencePair(await bounce(data[0]), await bounce(data[1]));
}
export async function videoZip(
  versions: number[],
  data: ProductionData[],
  b: Brief,
  notes: string[],
  open: number,
) {
  if (!notes.every(safeField) || versions[0] === versions[1])
    throw Error(
      "Chọn hai bản, điền ghi chú giao riêng và bỏ đường dẫn hoặc thông tin cá nhân.",
    );
  const files: [string, ArrayBuffer][] = [],
    entries = [];
  for (const [i, d] of data.entries()) {
    const revision = versions[i],
      target = i === 0 ? b.long : b.short;
    if (!d.check)
      throw Error("Bản " + revision + " chưa đo. Mở bản, đo và lưu lại.");
    const audio = await checkedAudio(d);
    const name = i === 0 ? "main.wav" : "short.wav";
    const wav = pcmWave(audio.channels, audio.rate, d.bits ?? 24);
    const result = await checkVideo(new File([wav], name), d, target, b);
    if (mediaKey(result.proof) !== mediaKey(d.check.proof))
      throw Error("Sai WAV đã đo ở bản " + revision);
    files.push([name, wav]);
    entries.push({
      name,
      revision,
      target,
      note: notes[i],
      frames: result.frames,
      rate: result.proof.rate,
      channels: result.proof.channels,
      pcm: result.proof.subtype,
      issues: result.issues,
    });
  }
  const draft = !!open || entries.some((e) => e.issues.length > 0);
  const manifest = { draft, unresolved: open, brief: b, files: entries };
  const encode = (s: string) => new TextEncoder().encode(s).buffer;
  files.push(
    ["manifest.json", encode(JSON.stringify(manifest, null, 2))],
    [
      "ghi-chu.json",
      encode(
        JSON.stringify(
          {
            status: draft ? "Bản nháp" : "Bản nghe",
            limit: "Chưa kiểm với giọng thật",
            notes: entries.map((x) => ({
              file: x.name,
              revision: x.revision,
              note: x.note,
            })),
          },
          null,
          2,
        ),
      ),
    ],
  );
  return { blob: packFiles(files), draft, entries };
}
