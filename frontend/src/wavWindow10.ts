import { inspectPcm } from "./pcm10";
import type { Clip } from "./comparison10";

export type WaveSource = {
  file: Blob;
  channels: 1 | 2;
  rate: number;
  floating: boolean;
  bytes: number;
  offset: number;
  frames: number;
};

async function view(file: Blob, offset: number, count: number) {
  const bytes = await file.slice(offset, offset + count).arrayBuffer();
  if (bytes.byteLength !== count) throw Error("Đọc thiếu dữ liệu WAV.");
  return new DataView(bytes);
}
const code = (v: DataView, at: number) =>
  String.fromCharCode(...new Uint8Array(v.buffer, at, 4));

/** Read only RIFF headers and the requested region, including on multi-minute exports. */
export async function openWave(file: Blob): Promise<WaveSource> {
  const header = await view(file, 0, 12);
  const end = 8 + header.getUint32(4, true);
  if (
    code(header, 0) !== "RIFF" ||
    code(header, 8) !== "WAVE" ||
    end > file.size
  )
    throw Error("Chọn WAV RIFF nguyên vẹn.");
  let fmt: DataView | undefined;
  for (let n = 0, pos = 12; n < 512 && pos + 8 <= end; n++) {
    const chunk = await view(file, pos, 8);
    const size = chunk.getUint32(4, true),
      name = code(chunk, 0);
    pos += 8;
    if (pos + size > end) throw Error("WAV bị thiếu phần cuối.");
    if (name === "fmt " && size >= 16)
      fmt = await view(file, pos, Math.min(size, 40));
    if (name === "data" && fmt) {
      const channels = fmt.getUint16(2, true),
        rate = fmt.getUint32(4, true),
        width = fmt.getUint16(12, true),
        bits = fmt.getUint16(14, true);
      let kind = fmt.getUint16(0, true);
      if (kind === 65534) {
        const guid = [0, 0, 16, 0, 128, 0, 0, 170, 0, 56, 155, 113];
        if (
          fmt.byteLength < 40 ||
          fmt.getUint16(16, true) < 22 ||
          !guid.every((x, i) => fmt!.getUint8(28 + i) === x)
        )
          throw Error("Định dạng WAV mở rộng chưa hỗ trợ.");
        kind = fmt.getUint32(24, true);
      }
      if (
        (channels !== 1 && channels !== 2) ||
        rate < 8000 ||
        rate > 96000 ||
        width !== (channels * bits) / 8 ||
        !(
          (kind === 1 && [16, 24, 32].includes(bits)) ||
          (kind === 3 && bits === 32)
        )
      )
        throw Error(
          "Dùng WAV PCM 16/24/32 bit hoặc float 32 bit, mono hoặc stereo, 8–96 kHz.",
        );
      if (size % width || size / width < rate / 4)
        throw Error("Cần ít nhất 0,25 giây và đủ khung mẫu.");
      return {
        file,
        channels,
        rate,
        floating: kind === 3,
        bytes: bits / 8,
        offset: pos,
        frames: size / width,
      };
    }
    pos += size + (size % 2);
  }
  throw Error("Không tìm thấy phần âm thanh trong WAV.");
}
export const secondsOf = (wav: WaveSource) => wav.frames / wav.rate;
export async function excerpt(
  wav: WaveSource,
  start: number,
  seconds: number,
): Promise<Clip> {
  const { rate, channels, bytes, frames, file, offset, floating } = wav;
  const length = Math.round(rate * seconds),
    begin = Math.round(start * rate);
  if (
    !Number.isFinite(start + seconds) ||
    start < 0 ||
    seconds < 0.25 ||
    seconds > 12 ||
    begin + length > frames
  )
    throw Error(
      "Mốc nghe vượt giới hạn. Chọn đoạn 0,25–12 giây nằm trong WAV.",
    );
  const data = await view(
    file,
    offset + begin * channels * bytes,
    length * channels * bytes,
  );
  const values = Array.from(
    { length: channels },
    () => new Float32Array(length),
  );
  for (let i = 0, p = 0; i < length; i++) {
    for (const ch of values) {
      const x = floating
        ? data.getFloat32(p, true)
        : bytes === 2
          ? data.getInt16(p, true) / 32768
          : bytes === 3
            ? (data.getInt16(p + 1, true) * 256 + data.getUint8(p)) / 8388608
            : data.getInt32(p, true) / 2147483648;
      if (!Number.isFinite(x) || Math.abs(x) > 16)
        throw Error("Mẫu WAV bất thường. Kiểm lại bản xuất.");
      ch[i] = x;
      p += bytes;
    }
  }
  return { channels: values, rate };
}

export function windowStats(c: Clip) {
  const readings = c.channels.map((ch) => inspectPcm(ch));
  const peak = Math.max(...readings.map((r) => r.peak));
  const rms = Math.sqrt(
    readings.reduce((s, r) => s + r.rms ** 2, 0) / readings.length,
  );
  const frames = c.channels[0].length;
  let first = -1,
    last = -1;
  for (let i = 0; i < frames; i++)
    if (c.channels.some((ch) => Math.abs(ch[i]) > 0.001)) {
      if (first < 0) first = i;
      last = i;
    }
  return {
    peak,
    rms,
    first: first < 0 ? null : first / c.rate,
    tail: last < 0 ? null : (frames - last - 1) / c.rate,
  };
}
export const dbfs = (x: number) =>
  x > 0 ? (20 * Math.log10(x)).toFixed(1) + " dBFS" : "−∞ dBFS";
