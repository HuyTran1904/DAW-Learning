import { finalLabel } from "./handoff";
import { answers } from "./work16";
import type { WorkVersion, WaveProof } from "./models";
import { localProof } from "./localWave17";
import { channels, decodeLocal } from "./region17";
import { wave24 } from "./pcm10";

export const shareFields: [string, string][] = [
  ["publicGoal", "Mục tiêu"],
  ["publicRole", "Vai trò"],
  ["publicIssue", "Vấn đề nghe được"],
  ["publicEdit", "Điều đã thay đổi"],
  ["publicTime", "Mốc đối chiếu"],
  ["publicResult", "Kết quả và quyết định"],
  ["publicLimit", "Điều còn hạn chế"],
];
export function unsafeNote(value: string) {
  return /[a-z]:[\\/]|\\\\|(?:^|\s)\/(?:users|home|mnt)\/|[a-f\d]{64}|\S+@\S+\.\S+/i.test(
    value,
  );
}
function escape(s: string) {
  return s
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}
export function pageHTML(version: WorkVersion, audio: boolean) {
  const v = answers(version.data);
  const rows = shareFields.flatMap(([id, title]) => {
    const value = v[id]?.trim();
    return value && !unsafeNote(value)
      ? [
          "<section><h2>" +
            title +
            "</h2><p>" +
            escape(value) +
            "</p></section>",
        ]
      : [];
  });
  const media = audio
    ? "<h2>Trước khi sửa · " +
      (v.take === "Giữ B" ? "B" : "A") +
      '</h2><audio controls preload="none" src="./before.wav"></audio><h2>Bản thử sau sửa · C</h2><audio controls preload="none" src="./after.wav"></audio>'
    : "";
  return (
    '<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dự án mô phỏng</title><style>body{background:#141518;color:#eee6dc;font:17px/1.55 system-ui;margin:5% auto;max-width:720px;padding:24px;overflow-wrap:anywhere}h1{font-size:2em}h2{color:#efca91;font-size:1em}p{white-space:pre-wrap}section{border-top:1px solid #47434a}small{color:#aadbd5}audio{width:100%}</style><body><small>Dự án mô phỏng</small><h1>Phối cho ca sĩ</h1>' +
    (v.versionC && !audio ? "<p>Bản thử sau sửa · C</p>" : "") +
    "<p>" +
    finalLabel(v) +
    "</p>" +
    rows.join("") +
    media +
    "<p>Học viên tự trình bày. Chưa được kiểm chứng độc lập.</p></body></html>"
  );
}
export async function cleanWave(file: File, expected: WaveProof) {
  if (file.size > 96 * 1024 ** 2 || !file.name.toLowerCase().endsWith(".wav"))
    throw Error("Chọn WAV dưới 96 MiB.");
  const source = new File([await file.arrayBuffer()], "source.wav");
  const measured = await localProof(source, expected.slot);
  if (
    measured.digest !== expected.digest ||
    measured.seconds !== expected.seconds ||
    measured.rate !== expected.rate ||
    measured.channels !== expected.channels
  )
    throw Error(
      "WAV không khớp bản đã lưu. Chọn lại đúng tệp hoặc xuất văn bản.",
    );
  if (![44100, 48000].includes(measured.rate) || measured.peak > 1)
    throw Error(
      "Chỉ đóng gói WAV 44,1 hoặc 48 kHz có đỉnh mẫu không vượt 0 dBFS. Hãy xuất văn bản.",
    );
  const buffer = await decodeLocal(source, measured);
  // Rebuild the RIFF container from PCM alone. No chunks, names or paths from the input.
  return wave24(channels(buffer), buffer.sampleRate);
}

// ZIP STORE for three fixed ASCII filenames. Standard CRC-32, no dates from the user's files.
const table = Uint32Array.from({ length: 256 }, (_, n) => {
  for (let i = 0; i < 8; i++) n = (n >>> 1) ^ (n & 1 ? 0xedb88320 : 0);
  return n >>> 0;
});
export function bundle(html: string, before: ArrayBuffer, after: ArrayBuffer) {
  return packFiles([["index.html",new TextEncoder().encode(html).buffer],["before.wav",before],["after.wav",after]])
}
export function packFiles(files:[string,ArrayBuffer][]) {
  const encoder = new TextEncoder();
  const local: BlobPart[] = [],
    central: Uint8Array<ArrayBuffer>[] = [];
  let offset = 0;
  function add(name: string, data: Uint8Array<ArrayBuffer>) {
    const label = encoder.encode(name);
    let crc = -1;
    for (const n of data) crc = table[(crc ^ n) & 255] ^ (crc >>> 8);
    const head = new Uint8Array(30 + label.length),
      view = new DataView(head.buffer);
    view.setUint32(0, 0x04034b50, true);
    view.setUint16(4, 20, true);
    view.setUint16(12, 33, true);
    view.setUint32(14, ~crc, true);
    view.setUint32(18, data.byteLength, true);
    view.setUint32(22, data.byteLength, true);
    view.setUint16(26, label.length, true);
    head.set(label, 30);
    const entry = new Uint8Array(46 + label.length),
      index = new DataView(entry.buffer);
    index.setUint32(0, 0x02014b50, true);
    index.setUint16(4, 20, true);
    entry.set(head.subarray(4, 30), 6);
    index.setUint32(42, offset, true);
    entry.set(label, 46);
    local.push(head, data);
    central.push(entry);
    offset += head.length + data.byteLength;
  }
  for(const [name,data] of files){
    if(!/^[a-z0-9_-]+\.(?:html|wav|json|mid)$/i.test(name))throw Error("Tên tệp không hợp lệ.")
    add(name,new Uint8Array(data))
  }
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, files.length, true);
  end.setUint16(10, files.length, true);
  end.setUint32(
    12,
    central.reduce((n, b) => n + b.length, 0),
    true,
  );
  end.setUint32(16, offset, true);
  return new Blob([...local, ...central, end.buffer], {
    type: "application/zip",
  });
}
