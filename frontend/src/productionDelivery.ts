import type { WaveProof } from "./models";
import {
  bars,
  lengthOf,
  master,
  mixdown,
  type AudioPair,
  type Mix,
} from "./productionAudio";
import { localProof } from "./localWave17";
import { readMedia, mediaFile, mediaKey, sourceAudio } from "./productionMedia";
import { pcmWave } from "./pcm10";
import { unsafeNote, packFiles } from "./share17";

export type Check = {
  proof: WaveProof;
  duplicate: boolean;
  quiet: number;
  stems: Record<string, WaveProof>;
};
export type ProductionData = {
  mix: Mix;
  source: number;
  external?: WaveProof;
  reference?: WaveProof;
  projectId?: string;
  feedback?: import("./productionReview").Feedback[];
  cut?: {
    from: number;
    seconds: number;
    voice?: number;
    duck?: number;
    fade?: number;
  };
  marks: number[];
  unit: "Ô" | "Giây";
  text: Record<string, string>;
  step: number;
  capture?: Mix;
  rate: 44100 | 48000;
  bits?: 16 | 24;
  check?: Check;
};
export const sourceDuration = (d: ProductionData) =>
  d.external?.seconds ?? lengthOf(d.mix);
export const duration = (d: ProductionData) =>
  d.cut?.seconds ?? sourceDuration(d);
export function markers(d: ProductionData) {
  return d.marks.map((n) =>
    d.unit === "Ô" ? ((n - 1) * 240) / d.mix.piece.bpm : n,
  );
}
async function uncut(d: ProductionData): Promise<AudioPair> {
  if (!d.external)
    return mixdown(d.mix, 0, bars(d.mix), "Tất cả", false, d.rate);
  const original = await sourceAudio(d.external);
  return d.mix.master || d.mix.mono || d.mix.drive
    ? master(original, d.mix)
    : original;
}
export function crop(a: AudioPair, cut: NonNullable<ProductionData["cut"]>) {
  const start = Math.round(cut.from * a.rate),
    length = Math.round(cut.seconds * a.rate);
  if (
    !Number.isSafeInteger(start) ||
    !Number.isSafeInteger(length) ||
    start < 0 ||
    length <= 0 ||
    start + length > a.channels[0].length
  )
    throw Error(
      "Vùng cắt vượt nguồn. Rút đoạn hoặc viết lại đuôi trước khi thử.",
    );
  const voice = (cut.voice ?? 0) * a.rate,
    fade = (cut.fade ?? 0) * a.rate;
  const gain = 10 ** ((cut.duck ?? 0) / 20);
  return {
    rate: a.rate,
    channels: a.channels.map((c) => {
      const clip = c.slice(start, start + length);
      for (let i = 0; i < length; i++) {
        // A three-second voice window, with 100 ms ramps, independent of the ending.
        const env = Math.max(
          0,
          Math.min(
            1,
            (i - voice) / (0.1 * a.rate),
            (voice + 3 * a.rate - i) / (0.1 * a.rate),
          ),
        );
        clip[i] *=
          (1 + (gain - 1) * env) *
          (fade > 0 ? Math.min(1, (length - 1 - i) / fade) : 1);
      }
      return clip;
    }),
  };
}
export async function bounce(d: ProductionData): Promise<AudioPair> {
  const a = await uncut(d);
  return d.cut ? crop(a, d.cut) : a;
}
export async function renderFile(d: ProductionData) {
  const a = await bounce(d);
  return new File([pcmWave(a.channels, a.rate, d.bits ?? 24)], "master.wav", {
    type: "audio/wav",
  });
}
export async function measure(
  d: ProductionData,
  compare?: File,
): Promise<Check> {
  const file = await renderFile(d);
  const { audio, duplicated, proof } = await readMedia(file);
  if (compare && mediaKey(await localProof(compare, "A")) !== mediaKey(proof))
    throw Error(
      "Khác phiên bản hoặc định dạng. Xuất lại bản này. Với WAV từ DAW, chọn Dùng WAV riêng ở Yêu cầu.",
    );
  if (!proof.peak) throw Error("Tệp im hoàn toàn. Kiểm nguồn và vùng xuất.");
  let longest = 0,
    run = 0;
  const [l, r] = audio.channels;
  for (let i = 0; i < l.length; i++) {
    if (!l[i] && !r?.[i]) longest = Math.max(longest, ++run);
    else run = 0;
  }
  await mediaFile(mediaKey(proof), file);
  return {
    proof,
    duplicate: duplicated,
    quiet: longest / audio.rate,
    stems: {},
  };
}
// Reattach media by content only. A restored notebook may be opened on another PC.
export async function attachMedia(d: ProductionData, files: File[]) {
  const expected = [
    ...(d.external ? [d.external] : []),
    ...(d.reference ? [d.reference] : []),
    ...(d.check ? [d.check.proof, ...Object.values(d.check.stems)] : []),
  ].map(mediaKey);
  for (const f of files) {
    const key = mediaKey(await localProof(f, "A"));
    if (!expected.includes(key))
      throw Error("WAV không thuộc bản này. Giữ nguyên liên kết cũ.");
    await mediaFile(key, f);
  }
}
export async function checkedAudio(d: ProductionData) {
  const proof = d.check!.proof;
  try {
    return await sourceAudio(proof);
  } catch {
    if (d.external) throw Error("Nối lại tệp WAV đã đo cho bản này.");
    const file = await renderFile(d);
    await attachMedia(d, [file]);
    return sourceAudio(proof);
  }
}
export const stemNames = ["drums.wav", "bass.wav", "music.wav", "voice.wav"];
export function problems(d: ProductionData): string[] {
  const c = d.check,
    t = d.text;
  if (!c) return ["Cần kiểm lại bản hiện tại."];
  const p = c.proof,
    list: string[] = [];
  if (p.rate !== d.rate || p.subtype !== "PCM_" + (d.bits ?? 24))
    list.push("Sai tần số hoặc độ sâu bit. Xuất lại đúng yêu cầu.");
  if (t.width === "Stereo" && (p.channels !== 2 || c.duplicate))
    list.push("Chưa có hai kênh khác nhau. Kiểm mix và xuất stereo.");
  if (t.width === "Mono" && p.channels !== 1)
    list.push("Cần tệp một kênh. Xuất mono trong DAW.");
  if (p.peak >= 1) list.push("Đỉnh chạm toàn thang. Kiểm lại trước khi giao.");
  if (
    (t.min && p.seconds < Number(t.min)) ||
    (t.max && p.seconds > Number(t.max))
  )
    list.push("Ngoài thời lượng yêu cầu.");
  if (
    markers(d).some((x) => x < 0 || x >= p.seconds) ||
    d.marks[0] === d.marks[1]
  )
    list.push("Chọn hai mốc khác nhau trong bản.");
  if (c.quiet >= 1 && t.quietOK !== "yes")
    list.push("Nghe lại khoảng im từ một giây và xác nhận ý đồ.");
  if (
    t.stems === "yes" &&
    (!included(d).length ||
      stemNames.some((n) => t[n] === "yes" && !c.stems[n]) ||
      t.origin !== "yes")
  )
    list.push("Kiểm tên, đủ lớp và xác nhận cùng điểm đầu.");
  return list;
}
export async function readStems(files: File[], d: ProductionData) {
  const main = d.check!.proof;
  const out: Record<string, WaveProof> = {};
  for (const file of files) {
    const name = file.name;
    if (!stemNames.includes(name) || d.text[name] !== "yes" || out[name])
      throw Error("Tên stem trùng hoặc ngoài danh sách yêu cầu.");
    const { proof: p } = await readMedia(file);
    if (
      p.rate !== main.rate ||
      p.subtype !== main.subtype ||
      Math.abs(p.seconds - main.seconds) > 0.5 / main.rate ||
      !p.peak
    )
      throw Error(
        name + " · kiểm tần số, số bit, tiếng và độ dài từ cùng điểm đầu.",
      );
    await mediaFile(mediaKey(p), file);
    out[name] = p;
  }
  return out;
}
export const publicFields = [
  ["role", "Vai trò"],
  ["request", "Yêu cầu"],
  ["edit", "Thay đổi sau phản hồi"],
  ["learned", "Bài học"],
  ["handover", "Ghi chú giao"],
  ["originNote", "Nguồn âm và quyền"],
  ["scope", "Phạm vi chia sẻ"],
];
export function safeField(x: string) {
  return (
    !!x.trim() &&
    !unsafeNote(x) &&
    !/(?:[\\/@]|https?:|AIza|BEGIN .*KEY|api[ _-]?key|bearer|token\s*=|[A-Za-z0-9_+-]{24,})/i.test(
      x,
    ) &&
    !/\p{C}/u.test(x)
  );
}
export function included(d: ProductionData) {
  return d.text.stems === "yes"
    ? Object.keys(d.check?.stems ?? {}).filter(
        (n) => stemNames.includes(n) && d.text[n] === "yes",
      )
    : [];
}
export async function deliveryZip(
  d: ProductionData,
  revision: number,
  versions: number[],
  fields: Record<string, string>,
  open = 0,
) {
  if (!d.check || problems(d).length) throw Error("Kiểm bản giao trước.");
  const json = Object.fromEntries(
    publicFields.map(([k, title]) => [title, fields[k] ?? ""]),
  );
  if (!Object.values(json).every(safeField))
    throw Error(
      "Điền đủ các mục chia sẻ. Bỏ thông tin riêng, khóa, liên kết và đường dẫn.",
    );
  const cues = markers(d).map((x) => x.toFixed(2) + " s");
  const list = included(d);
  const catalog = {
    selected: revision,
    ...(open ? { draft: true, unresolved: open } : {}),
    versions,
    cues,
    notes: json,
    files: ["master.wav", ...list],
  };
  const clean = (x: string) =>
    x.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
  const html =
    '<meta charset="utf-8"><title>Hồ sơ sản phẩm</title><style>body{font:1rem/1.65 system-ui;max-width:42rem;margin:5vh auto;background:#101319;color:#f3f5f8}a{color:#e5c17a}</style>' +
    "<h1>Bản " +
    revision +
    (open ? " · Nháp · còn " + open + " ý kiến mở" : "") +
    '</h1><a href="master.wav">Mở bản nghe</a><p>' +
    cues.join(" · ") +
    "</p>" +
    Object.entries(json)
      .map(([k, v]) => "<h2>" + k + "</h2><p>" + clean(v) + "</p>")
      .join("");
  const encode = (v: string) => new TextEncoder().encode(v).buffer;
  const result: [string, ArrayBuffer][] = [
    ["index.html", encode(html)],
    ["manifest.json", encode(JSON.stringify(catalog, null, 2))],
  ];
  for (const name of catalog.files) {
    const proof = name === "master.wav" ? d.check.proof : d.check.stems[name];
    const audio =
      name === "master.wav" ? await checkedAudio(d) : await sourceAudio(proof);
    const file = pcmWave(audio.channels, audio.rate, d.bits ?? 24);
    if (
      mediaKey(await localProof(new File([file], name), "A")) !==
      mediaKey(proof)
    )
      throw Error("Dữ liệu âm thanh đã khác bản đo.");
    result.push([name, file]);
  }
  return packFiles(result);
}
