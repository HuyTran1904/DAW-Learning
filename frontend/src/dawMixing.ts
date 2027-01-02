import type { AudioPair } from "./productionAudio";
import type { WaveProof } from "./models";
export type Stem = {
  proof: WaveProof;
  audio: AudioPair;
  offset: number;
  db: number;
  mute: boolean;
};
export const roles = ["Trống", "Bass", "Nền", "Dẫn"];
export function combine(
  parts: Stem[],
  start: number,
  seconds: number,
  mono: boolean,
) {
  const rate = parts[0]?.audio.rate;
  if (!rate || parts.every((x) => x.mute))
    throw Error("Chọn ít nhất một lớp phát.");
  if (parts.some((x) => x.audio.rate !== rate))
    throw Error(
      "Khác sample rate. Xuất lại cùng tần số để ghép. Vẫn nghe riêng được.",
    );
  const end = Math.max(
    ...parts.map((x) => x.offset + x.audio.channels[0].length / rate),
  );
  if (start >= end) throw Error("Vùng nghe nằm ngoài các tệp.");
  const frames = Math.round(Math.min(seconds, end - start) * rate);
  const channels = [new Float32Array(frames), new Float32Array(frames)];
  for (const stem of parts) {
    if (stem.mute) continue;
    const [l, r = l] = stem.audio.channels,
      shift = Math.round(rate * (start - stem.offset)),
      gain = 10 ** (stem.db / 20);
    for (
      let i = Math.max(0, -shift);
      i < Math.min(frames, l.length - shift);
      i++
    ) {
      const x = l[i + shift],
        y = r[i + shift];
      channels[0][i] += (mono ? (x + y) / 2 : x) * gain;
      channels[1][i] += (mono ? (x + y) / 2 : y) * gain;
    }
  }
  return { channels, rate };
}
export const drills = [
  {
    layer: "Nền",
    at: 2,
    task: "Lớp nào nhô lên? Chọn bản nổi hơn và mốc đầu.",
    why: "Từ 2 đến 3 s, nền tăng 6 dB. Thử hạ riêng fader nền rồi so lại.",
  },
  {
    layer: "Bass",
    at: 1,
    task: "Đuôi nào còn chạm cú trống giây thứ hai?",
    why: "Bass từ 1 s kéo qua kick ở 2 s thêm 0,2 s. Chồng thời gian đo được, độ rõ cần tự nghe.",
  },
  {
    layer: "Dẫn",
    at: 1,
    task: "Đuôi câu nào vang hơn? So cả câu đầu cần rõ và câu cuối cần rộng.",
    why: "Nguồn khô giữ nguyên. Tăng hai tiếng vọng ngắn ở câu 1 s và 3 s. Có thể giữ bản cũ nếu câu đầu rõ hơn.",
  },
  {
    layer: "Dẫn",
    at: 1,
    task: "Nghe nhỏ, chuyển stereo rồi mono. Bản nào mất lớp khi cộng?",
    why: "Từ 1 s, hai kênh của lớp dẫn trái dấu nên triệt khi cộng. Không phải mọi thay đổi mono đều là lỗi.",
  },
];
// Four-second technical signals. The control uses two identical buffers.
export function stimulus(
  index: number,
  altered: boolean,
  mono = false,
  fader = 0,
): AudioPair {
  const rate = 24000,
    l = new Float32Array(rate * 4),
    r = new Float32Array(l.length);
  const tone = (t: number, hz: number, len: number) =>
    t < 0 || t >= len
      ? 0
      : Math.sin(t * hz * 2 * Math.PI) * Math.min(1, t * 150, (len - t) * 90);
  for (let i = 0; i < l.length; i++) {
    const t = i / rate;
    const kick = 0.105 * tone(t % 1, 78, 0.13) * Math.exp(-12 * (t % 1));
    const bed =
      0.044 *
      tone(t, 265, 4) *
      (index === 0 && altered && t >= 2 && t < 3
        ? 10 ** ((6 + fader) / 20)
        : 1);
    const bass =
      index === 1 ? 0.075 * tone(t - 1, 54, altered ? 1.2 : 0.82) : 0;
    const dry = (x: number) =>
      0.05 * (tone(x - 1, 480, 0.23) + tone(x - 3, 640, 0.28));
    const tail =
      index === 2
        ? (altered ? 0.55 : 0.1) * (dry(t - 0.19) + 0.5 * dry(t - 0.38))
        : 0;
    const lead =
      index === 3
        ? 0.06 * tone(t - 1, 480, 2)
        : index === 2
          ? dry(t) + tail
          : 0;
    l[i] = kick + bed + bass + lead;
    r[i] = kick + bed + bass + (index === 3 && altered ? -lead : lead);
    if (mono) l[i] = r[i] = (l[i] + r[i]) / 2;
  }
  return { rate, channels: [l, r] };
}
export function trial(n: number) {
  const slot = (n * 3 + 1) % 5;
  return {
    index: slot === 4 ? Math.floor(n / 5) % 4 : slot,
    control: slot === 4,
    side: (n + Math.floor(n / 5) * 2) % 2 ? "A" : "B",
  };
}
