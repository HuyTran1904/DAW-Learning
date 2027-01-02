import { acceptNote, decisions } from "./productionReview";
import { localProof } from "./localWave17";
import type { PageRow, WaveProof } from "./models";
import { mediaFile, mediaKey } from "./productionMedia";
import type { ProductionData } from "./productionDelivery";
import { initMix } from "./productionAudio";

export type Asset = {
  key: string;
  roles: string[];
  proof: WaveProof;
  file?: File;
};
type Entry = { key: string; roles: string[]; size: number; path: string };
type Manifest = {
  schema: 1;
  id: string;
  project: string;
  lane: string;
  pages: string[];
  saved: string[];
  draft: boolean;
  assets: Entry[];
};
const MiB = 1024 ** 2,
  capacity = 512 * MiB;
type Progress = (s: string) => void;
export function snapshots(rows: PageRow[], d: ProductionData) {
  const pages = rows.map((r) => r.payload),
    last = JSON.stringify(d),
    draft = pages.at(-1) !== last;
  if (draft) pages.push(last);
  return { pages, draft, saved: rows.map((r) => r.saved) };
}
export function inventory(pages: string[], draft: boolean) {
  const result = new Map<string, Asset>();
  pages.forEach((page, i) => {
    const d: ProductionData = JSON.parse(page);
    function add(w: WaveProof | undefined | null, name: string) {
      if (!w) return;
      const key = mediaKey(w),
        asset = result.get(key) ?? { key, roles: [] as string[], proof: w };
      asset.roles.push(
        (draft && i === pages.length - 1 ? "Nháp" : "Bản " + (i + 1)) +
          " · " +
          name,
      );
      result.set(key, asset);
    }
    add(d.external, d.capture ? "Nguồn A/B" : "Nguồn");
    add(d.mix.piece.wave, "Bản 16 ô");
    add(d.reference, "Tham khảo");
    add(d.check?.proof, "Bản đã đo");
    if (d.check)
      Object.entries(d.check.stems).forEach(([name, w]) => add(w, name));
  });
  return [...result.values()];
}
export async function locate(
  assets: Asset[],
  signal: AbortSignal,
  progress: Progress,
) {
  for (const [i, x] of assets.entries()) {
    signal.throwIfAborted();
    progress("Tìm WAV " + (i + 1) + " / " + assets.length);
    const f = await mediaFile(x.key)
      .catch(() => mediaFile(x.proof.digest))
      .catch(() => undefined);
    if (
      f &&
      (await localProof(f, "A", signal)
        .then((p) => mediaKey(p) === x.key)
        .catch(() => false))
    )
      x.file = f;
  }
  return assets;
}
export async function sha(blob: Blob) {
  const bytes = await crypto.subtle.digest("SHA-256", await blob.arrayBuffer());
  return Array.from(new Uint8Array(bytes), (b) =>
    b.toString(16).padStart(2, "0"),
  ).join("");
}
function valid(
  ok: unknown,
  msg = "Sai cấu trúc hoặc phiên bản gói học tập.",
): asserts ok {
  if (!ok) throw Error(msg);
}
function exact(o: object, keys: string) {
  valid(o && Object.keys(o).sort().join(",") === keys);
}
function validate(m: Manifest) {
  exact(m, "assets,draft,id,lane,pages,project,saved,schema");
  valid(
    m.schema === 1 &&
      typeof m.id === "string" &&
      /^[0-9a-f]{64}$/.test(m.id) &&
      typeof m.project === "string" &&
      m.project.trim() &&
      m.project.length <= 60 &&
      ["pop", "rap", "house", "final"].includes(m.lane) &&
      typeof m.draft === "boolean" &&
      Array.isArray(m.pages) &&
      m.pages.length > 0 &&
      m.pages.length <= 128 &&
      Array.isArray(m.assets),
  );
  valid(
    Array.isArray(m.saved) &&
      m.saved.length === m.pages.length - Number(m.draft) &&
      m.saved.every(
        (s) =>
          typeof s === "string" && /^\d{4}-\d\d-\d\d \d\d:\d\d:\d\dZ$/.test(s),
      ),
  );
  const defaults = initMix();
  for (const s of m.pages) {
    valid(typeof s === "string" && s.length <= 120000);
    const d = JSON.parse(s) as ProductionData;
    valid(
      d &&
        d.mix &&
        d.text &&
        Array.isArray(d.marks) &&
        d.marks.length === 2 &&
        d.marks.every(Number.isFinite),
    );
    for (const mix of [d.mix, d.capture].filter((x) => !!x)) {
      for (const k of Object.keys(defaults) as (keyof typeof defaults)[]) {
        valid(
          typeof mix[k] === typeof defaults[k] &&
            mix[k] !== null &&
            (typeof mix[k] !== "number" || Math.abs(Number(mix[k])) <= 10000),
        );
      }
      valid(
        mix.piece.bars.length === 16 &&
          Array.isArray(mix.sections) &&
          Array.isArray(mix.pan) &&
          Array.isArray(mix.gain),
      );
      for (const [k, v] of Object.entries(defaults.synth)) {
        const x = mix.synth[k as keyof typeof defaults.synth];
        valid(
          typeof x === typeof v &&
            (typeof x !== "number" || Math.abs(x) <= 30000),
        );
      }
    }
  }
  const expected = inventory(m.pages, m.draft);
  valid(m.assets.length === expected.length, "Thiếu hoặc thừa mục tài nguyên.");
  const paths = new Set<string>();
  let size = 0;
  m.assets.forEach((a, i) => {
    exact(a, "key,path,roles,size");
    valid(
      a.key === expected[i].key &&
        JSON.stringify(a.roles) === JSON.stringify(expected[i].roles),
      "Sai liên kết phiên bản.",
    );
    valid(
      Number.isInteger(a.size) && a.size >= 0 && a.size <= 96 * MiB,
      "Dung lượng WAV không hợp lệ.",
    );
    valid(
      a.size
        ? /^audio\/[a-f0-9]{64}\.wav$/.test(a.path) && !paths.has(a.path)
        : a.path === "",
      "Đường dẫn lạ hoặc trùng tệp.",
    );
    paths.add(a.path);
    size += a.size;
  });
  return size;
}
export async function packStudy(
  data: Omit<Manifest, "schema" | "assets" | "id">,
  assets: Asset[],
  selected: string[],
  signal: AbortSignal,
  progress: Progress,
) {
  const entries: Entry[] = [],
    files: File[] = [];
  for (const [i, a] of assets.entries()) {
    signal.throwIfAborted();
    progress("Đóng gói " + (i + 1) + " / " + assets.length);
    const file = selected.includes(a.key) ? a.file : undefined;
    if (file) files.push(file);
    entries.push({
      key: a.key,
      roles: a.roles,
      size: file?.size ?? 0,
      path: file ? "audio/" + (await sha(file)) + ".wav" : "",
    });
  }
  const manifest: Manifest = {
    ...data,
    schema: 1,
    id: await sha(new Blob([data.lane, data.project, data.pages[0]])),
    assets: entries,
  };
  const size = validate(manifest);
  const header = new Blob([JSON.stringify(manifest)]);
  valid(
    header.size <= 6 * MiB && header.size + size + 68 <= capacity,
    "Gói quá lớn. Bỏ bớt WAV hoặc dùng sao lưu sổ.",
  );
  const len = new DataView(new ArrayBuffer(4));
  len.setUint32(0, header.size, true);
  return new Blob([len.buffer, await sha(header), header, ...files]);
}
// Only ordered raw byte ranges. No decompression, filesystem paths or links.
export async function unpackStudy(
  blob: Blob,
  signal: AbortSignal,
  progress: Progress,
) {
  valid(
    blob.size > 68 && blob.size <= capacity,
    "Gói bị cắt hoặc quá 512 MiB.",
  );
  const size = new DataView(await blob.slice(0, 4).arrayBuffer()).getUint32(
    0,
    true,
  );
  valid(
    size <= 6 * MiB && 68 + size <= blob.size,
    "Danh mục thiếu hoặc quá lớn.",
  );
  const header = blob.slice(68, 68 + size);
  valid(
    (await sha(header)) === (await blob.slice(4, 68).text()),
    "Danh mục bị hỏng.",
  );
  const m: Manifest = JSON.parse(await header.text());
  let offset = 68 + size;
  valid(validate(m) + offset === blob.size, "Thiếu hoặc thừa dữ liệu WAV.");
  valid(m.id === (await sha(new Blob([m.lane, m.project, m.pages[0]]))));
  const rows = m.pages.map((payload, i) => ({
    payload,
    saved: "",
    revision: i + 1,
  }));
  const checked = new Map<string, Promise<unknown>>();
  for (const r of rows) {
    const d: ProductionData = JSON.parse(r.payload);
    if (d.feedback === undefined) continue;
    valid(typeof d.projectId === "string" && Array.isArray(d.feedback));
    const ids = new Set<string>();
    for (const f of d.feedback) {
      valid(
        Array.isArray(f.alternatives) &&
          Array.isArray(f.actions) &&
          !ids.has(f.note.id),
      );
      ids.add(f.note.id);
      for (const n of [f.note, ...f.alternatives]) {
        valid(
          n.id === f.note.id &&
            n.revision === f.note.revision &&
            n.revision <= r.revision &&
            n.project === d.projectId,
        );
        const k = JSON.stringify(n);
        if (!checked.has(k)) checked.set(k, acceptNote(n, d.projectId, rows));
        await checked.get(k);
      }
      for (const a of f.actions)
        valid(
          Number.isInteger(a.revision) &&
            a.revision > 0 &&
            a.revision <= r.revision &&
            Number.isFinite(a.position) &&
            Number.isFinite(a.control) &&
            typeof a.why === "string" &&
            typeof a.heard === "boolean" &&
            typeof a.confirmed === "boolean" &&
            decisions.includes(a.decision),
        );
    }
  }
  const files = new Map<string, File>();
  for (const [i, a] of m.assets.entries()) {
    signal.throwIfAborted();
    progress("Kiểm WAV " + (i + 1) + " / " + m.assets.length);
    if (!a.size) continue;
    const f = new File([blob.slice(offset, offset + a.size)], "nguon.wav", {
      type: "audio/wav",
    });
    offset += a.size;
    valid("audio/" + (await sha(f)) + ".wav" === a.path, "WAV bị hỏng.");
    valid(
      mediaKey(await localProof(f, "A", signal)) === a.key,
      "WAV không khớp phiên bản.",
    );
    files.set(a.key, f);
  }
  return { m, files };
}
