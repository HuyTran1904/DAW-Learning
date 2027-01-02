import type {
  MidiRegion,
  Notebook,
  PageRow,
  PieceTake,
  PracticeScore,
  PracticeNote,
  WaveProof,
} from "./models";
import {
  initMix,
  mixdown,
  sequence,
  bars,
  tracks,
  type Track,
  type AudioPair,
} from "./productionAudio";
import {
  bounce,
  crop,
  duration,
  type ProductionData,
} from "./productionDelivery";
import { sourcePcmWave } from "./pcm10";
import { readMedia, mediaFile, mediaKey } from "./productionMedia";
import { packFiles } from "./share17";
import { sha } from "./studyPack";

export type Source = { id: string; label: string; d: ProductionData };
export type Assignment = {
  source: string;
  first: number;
  last: number;
  control: number;
  controlEnd: number;
  bpm: number;
  layer: string;
  goal: string;
  lesson: number;
  prediction: string;
  help: boolean;
  mode?: string;
};
export type Receipt = {
  id: string;
  plan: Assignment;
  kind: "out" | "web" | "return";
  midi?: string;
  wave?: WaveProof;
  digest?: string;
  reason?: string;
  listen?: { marker: number[]; length: number; midi: boolean; tiny: boolean };
  control?: WaveProof;
  stemRegion?: { start: number; len: number; mono: boolean };
  decision?: string;
  delta?: string[];
  job?: import("./DawJob").Job;
  stemSettings?: Record<string, Omit<import("./dawMixing").Stem, "audio">>;
  drill?: { turn: number; correct: boolean };
  tempo?: number;
  amount?: number;
  matched?: boolean;
  offset?: number;
  trackMap?: Record<string, string>;
  parent?: string;
};
export const blank: Assignment = {
  source: "",
  first: 7,
  last: 10,
  control: 3,
  controlEnd: 4,
  bpm: 96,
  layer: "Bass",
  goal: "Chừa hơi cuối ô 8, giữ điểm vào điệp khúc ô 9",
  lesson: 1,
  prediction: "",
  help: false,
};
export const emptyReceipt: Receipt = { id: "", plan: blank, kind: "out" };
export const route = (lane: string) =>
  "/learn/foundation/production?practice=fl&lane=" + lane;
export const resumeKey = (book: Notebook) =>
  JSON.stringify([
    "daw.practice",
    book.profile.trim().toLowerCase(),
    book.project.trim().toLowerCase(),
  ]);
export function sources(rows: PageRow[], takes: PieceTake[]): Source[] {
  return [
    ...takes.map((t) => {
      const mix = initMix(t.data);
      mix.sections = [{ name: "Nguồn", bars: 16, from: 1, shape: "full" }];
      return {
        id: "piece-" + t.revision,
        label: "16 ô · bản " + t.revision,
        d: {
          mix,
          source: t.revision,
          rate: 48000 as const,
          unit: "Ô" as const,
          marks: [1, 9],
          step: 0,
          text: {},
        },
      };
    }),
    ...rows.map((r) => ({
      id: "mix-" + r.revision,
      label: "Sản xuất · bản " + r.revision,
      d: JSON.parse(r.payload) as ProductionData,
    })),
  ];
}
export const audioOnly = (d: ProductionData) => !!(d.external || d.cut);
export const layers = ["Tất cả", ...tracks];
export const names: Record<Track, PracticeNote["layer"]> = {
  Kick: "Kick",
  Clap: "Clap",
  HiHat: "HiHat",
  Bass: "Bass",
  Nền: "Keys",
  Dẫn: "Lead",
};
export const table = {
  Kick: [10, 36],
  Clap: [10, 39],
  HiHat: [10, 42],
  Bass: [2],
  Keys: [1],
  Lead: [3],
};
export const seconds = (bar: number, p: Assignment) =>
  ((bar - 1) * 240) / p.bpm;
export const totalBars = (d: ProductionData, bpm: number) =>
  audioOnly(d) ? Math.ceil((duration(d) * bpm) / 240) : bars(d.mix);
export function score(d: ProductionData, p: Assignment): PracticeScore {
  const notes = sequence(d.mix, 0, bars(d.mix))
    .filter((n) => p.layer === "Tất cả" || n.layer === p.layer)
    .map((n) => ({ ...n, layer: names[n.layer] }));
  return { notes, bpm: p.bpm, start: p.first - 1, bars: p.last - p.first + 1 };
}
export function validate(d: ProductionData, p: Assignment) {
  const count = totalBars(d, p.bpm);
  if (
    !p.goal.trim() ||
    ![p.first, p.last, p.control, p.controlEnd, p.bpm].every(
      Number.isInteger,
    ) ||
    p.bpm < 40 ||
    p.bpm > 240 ||
    p.first < 1 ||
    p.last < p.first ||
    p.last > count ||
    p.control < 1 ||
    p.controlEnd < p.control ||
    p.controlEnd > count ||
    (p.first <= p.controlEnd && p.last >= p.control)
  )
    throw Error(
      "Chọn mục tiêu và hai vùng riêng trong " +
        count +
        " ô. Có thể dùng một ô đối chứng.",
    );
  if (!audioOnly(d) && p.bpm !== d.mix.piece.bpm)
    throw Error("Tempo khác bản gốc.");
  if (((p.last - p.first + 1) * 240) / p.bpm > 240)
    throw Error("Chọn đoạn ngắn hơn bốn phút.");
}
export function eventsFor(d: ProductionData, p: Assignment) {
  const start = (p.first - 1) * 1920,
    end = p.last * 1920;
  return sequence(d.mix, 0, bars(d.mix))
    .filter(
      (n) =>
        n.tick < end &&
        n.tick + n.length > start &&
        (p.layer === "Tất cả" || p.layer === n.layer),
    )
    .map((n) => ({
      ...n,
      tick: Math.max(0, n.tick - start),
      length: Math.min(end, n.tick + n.length) - Math.max(start, n.tick),
    }));
}
export async function sound(
  d: ProductionData,
  p: Assignment,
): Promise<AudioPair> {
  if (audioOnly(d)) {
    const from = seconds(p.first, p);
    return crop(await bounce(d), {
      from,
      seconds: Math.min(duration(d), seconds(p.last + 1, p)) - from,
    });
  }
  return mixdown(
    d.mix,
    0,
    p.last - p.first + 1,
    "Tất cả",
    false,
    d.rate,
    eventsFor(d, p),
  );
}
export const controlPlan = (p: Assignment) => ({
  ...p,
  first: p.control,
  last: p.controlEnd,
});
export const json = (value: unknown) =>
  new TextEncoder().encode(JSON.stringify(value, null, 2)).buffer;
export async function parseMidi(file: Blob): Promise<MidiRegion> {
  if (!file.size || file.size > 1048576)
    throw Error("Chọn MIDI có nốt, tối đa 1 MiB.");
  const r = await fetch("/api/v1/midi/region", {
    method: "POST",
    headers: { "x-classroom": "1" },
    body: file,
  });
  if (!r.ok)
    throw Error(
      "Không đọc được MIDI. Xuất SMF 0 hoặc 1, nhịp 4/4, tối đa 4096 nốt có điểm kết.",
    );
  return r.json();
}
export async function midiFile(d: ProductionData, p: Assignment) {
  const s = score(d, p);
  if (!eventsFor(d, p).length)
    throw Error("Lớp đang trống. Đổi vùng hoặc chọn Tất cả.");
  const r = await fetch("/api/v1/midi/region/export", {
    method: "POST",
    headers: { "x-classroom": "1", "content-type": "application/json" },
    body: JSON.stringify(s),
  });
  if (!r.ok)
    throw Error(
      "Không xuất được. Thử giảm độ dài vùng, kiểm nốt chồng cùng cao độ và quãng dịch.",
    );
  return new File([await r.blob()], "practice.mid");
}
export async function practicePackage(
  src: Source,
  p: Assignment,
  id: string,
  book: Notebook,
  lane: string,
) {
  const d = src.d;
  validate(d, p);
  const files: [string, ArrayBuffer][] = [],
    assets: object[] = [];
  const add = async (name: string, file: Blob, meta: object) => {
    const digest = await sha(file);
    assets.push({ name, digest, size: file.size, ...meta });
    files.push([name, await file.arrayBuffer()]);
    return digest;
  };
  let midi: string | undefined;
  if (!audioOnly(d)) {
    const f = await midiFile(d, p),
      parsed = await parseMidi(f);
    midi = await add("practice.mid", f, {
      format: 1,
      ppq: parsed.ppq,
      end: parsed.end,
      tracks: [...new Set(parsed.notes.map((x) => x.name))],
      channels: table,
    });
    await mediaFile("mid-" + midi, f);
  }
  let wave: WaveProof | undefined, control: WaveProof | undefined;
  for (const [i, plan] of [
    p,
    controlPlan({ ...p, layer: "Tất cả" }),
  ].entries()) {
    const a = await sound(d, plan);
    const file = new File(
      [sourcePcmWave(a.channels, a.rate, 24)],
      i ? "control.wav" : "reference.wav",
      { type: "audio/wav" },
    );
    const { proof } = await readMedia(file);
    if (!i && !proof.peak)
      throw Error("Đoạn chọn không có tiếng. Chọn lại lớp và vùng.");
    if (!i) {
      wave = proof;
      await mediaFile(mediaKey(proof), file);
    }
    if (i) {
      control = proof;
      await mediaFile(mediaKey(proof), file);
    }
    await add(file.name, file, {
      rate: a.rate,
      channels: a.channels.length,
      frames: a.channels[0].length,
      pcm: 24,
      first: plan.first,
      last: plan.last,
      sourceSeconds: seconds(plan.first, p),
      silent: !proof.peak,
    });
  }
  const map =
    "Kick 36, Clap 39, HiHat 42 ở kênh 10. Bass kênh 2, Keys kênh 1, Lead kênh 3.";
  const rule =
    "Nốt qua biên được đánh lại tại đầu hoặc kết thúc ở cuối vùng. Giữ khoảng nghỉ. Đuôi ngoài vùng không đi cùng. MIDI không chứa tiếng plugin hoặc hiệu ứng.";
  const text = [
    p.goal,
    "Ô " +
      p.first +
      "–" +
      p.last +
      " thành ô 1–" +
      (p.last - p.first + 1) +
      " ở " +
      p.bpm +
      " BPM, 4/4. Đối chứng ô " +
      p.control +
      "–" +
      p.controlEnd +
      ".",
    midi
      ? map + " " + rule
      : "Chỉ sửa theo audio. Tempo do bạn khai, chưa đo. Không có lớp tách.",
    midi
      ? "Chọn nhạc cụ trong project trống, nhập đúng track vào Piano roll. Giữ khoảng nghỉ đầu."
      : "Đặt WAV tham chiếu tại đầu Playlist.",
    "Giữ bản A. Thử một thay đổi trên B, nghe cả chỗ chuyển và đoạn đối chứng. Xuất từ cùng điểm đầu và nạp lại ở lần xuất này.",
  ].join("\n");
  await add(
    "phieu.html",
    new Blob([
      '<meta charset="utf-8"><title>Bài thực hành</title><pre style="white-space:pre-wrap;font:18px/1.7 system-ui;max-width:42em;margin:3em auto">' +
        text.replaceAll("&", "&amp;").replaceAll("<", "&lt;") +
        "</pre>",
    ]),
    {},
  );
  const project = await sha(
    new Blob([
      JSON.stringify([
        book.profile.toLowerCase(),
        book.project.toLowerCase(),
        lane,
      ]),
    ]),
  );
  files.push([
    "manifest.json",
    json({
      schema: 1,
      kind: "practice",
      id,
      project,
      source: p.source,
      sourceHash: await sha(new Blob([JSON.stringify(d)])),
      meter: "4/4",
      bpm: p.bpm,
      layer: p.layer,
      unit: "bar",
      first: p.first,
      last: p.last,
      localFirst: 1,
      sourceBeat: (p.first - 1) * 4,
      assets,
    }),
  ]);
  return {
    blob: packFiles(files),
    entry: { kind: "out", id, plan: p, midi, wave, control } as Receipt,
  };
}

export function place(x: Receipt) {
  if (x.job)
    return x.job.long
      ? "Bản " +
          x.job.long.split("-")[1] +
          " · 30 s" +
          (x.job.short ? " / bản " + x.job.short.split("-")[1] + " · 15 s" : "")
      : "Đề video";
  if (x.drill) return "Tín hiệu thử · 0–4 s";
  const p = x.plan;
  const region = x.stemRegion
    ? x.stemRegion.start + " s · " + x.stemRegion.len + " s"
    : "ô " + p.first + "–" + p.last;
  return (
    (p.source.startsWith("piece") ? "16 ô" : "Sản xuất") +
    " " +
    p.source.split("-")[1] +
    " · " +
    region
  );
}
export function viewed(book: Notebook, lane: string, n: number) {
  return resumeKey(book) + "-read-" + lane + "-" + n;
}
