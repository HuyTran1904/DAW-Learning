import { exercise } from "./trials10";
import { inspectPcm } from "./pcm10";
import type { Clip } from "./comparison10";

export const vocalTasks = {
  EQ: "Nghe thân nguyên âm quanh 1 kHz. Trong Parametric EQ 2 hạ một band hẹp rồi kiểm độ dễ hiểu cả câu.",
  Nén: "So phụ âm đầu và chữ ngân. Trong Fruity Compressor hạ Threshold vừa chạm chữ mạnh, nghe rõ nhịp hồi trước chữ tiếp.",
  Reverb:
    "Nghe khoảng nghỉ sau chữ cuối. Giữ Dry và giảm đuôi Reeverb 2 nếu chữ sau bị che.",
  Delay:
    "Đếm lần vọng thứ nhất sau 250 ms. Thử Fruity Delay 3 trên bản sao và nghe xem đuôi có đè lên chữ mới.",
  "Giảm xì":
    "Đặt mốc vào phụ âm xì. B chỉ hạ phần cao quanh mốc, không tự phát hiện chữ. Thử vẽ mức EQ cao giảm trong vùng này rồi nghe nguyên âm cạnh nó.",
  "Hơi thở":
    "Đặt mốc giữa hơi lấy vào. Hạ đoạn ngắn bằng automation âm lượng. Nếu đầu chữ cụt, rút vùng tác động.",
  "Dọn nền":
    "Chọn khoảng nghỉ có nhiễu. B hạ cả đoạn, gồm cả âm có ích. Dùng đường mức trong Playlist, so đuôi chữ và tránh tắt đột ngột.",
  "Nhân đôi":
    "B thêm bản sao trễ 22 ms. Nghe độ dày và màu rỗng khi cộng cùng nguồn. Trong Playlist thử dịch clip sao, rồi thay bằng lần hát khác.",
  "Lớp giọng":
    "Chọn lần hát phụ cùng lời. B cộng lớp ở mức thấp hơn. Trong Mixer bật tắt lớp phụ và kiểm phụ âm bị lặp.",
  "Bè hòa âm":
    "Chọn riêng bè hát theo hợp âm. B ghép bè vào câu chính. Hạ fader bè rồi kiểm nốt đứng ở chỗ hợp âm đổi.",
  "Ghép lượt":
    "Chọn cùng câu ở lượt khác. B chuyển sang lượt hai tại mốc bằng crossfade 30 ms. Thử điểm cắt trong khoảng nghỉ trên Playlist.",
  "Sửa cao độ":
    "Chọn bản đã sửa đúng một nốt, giữ nguyên độ dài và mốc. So rung tự nhiên với độ ổn định, bỏ qua nếu không có bản cùng nguồn.",
  "Sửa thời điểm":
    "Chọn bản đã chỉnh một phụ âm trong Playlist. Giữ nguyên lưới khi xuất. Nghe quan hệ với phách trước và sau chữ sửa.",
  "Khoảng cách micro":
    "Chọn lần thu ở khoảng cách khác với cùng hướng và gain. So độ gần, mức phòng và tiếng bụp sau cân mức. Khác biệt giữa hai lần hát cũng ảnh hưởng.",
  "Góc micro":
    "Chọn lần thu lệch trục ở cùng khoảng cách. Kiểm chữ bật hơi rồi so độ sáng, giữ gain cố định. Không thể suy ra vị trí chỉ từ phổ.",
} as const;
export type Task = keyof typeof vocalTasks;
export const second = (t: Task) =>
  [
    "Lớp giọng",
    "Bè hòa âm",
    "Ghép lượt",
    "Sửa cao độ",
    "Sửa thời điểm",
    "Khoảng cách micro",
    "Góc micro",
  ].includes(t);
export const marked = (t: Task) =>
  ["Ghép lượt", "Giảm xì", "Hơi thở", "Dọn nền"].includes(t);
export function vocalPair(
  t: Task,
  x: Float32Array,
  y?: Float32Array,
  at = 1,
): [Clip, Clip] | null {
  if (
    x.length !== 96000 ||
    inspectPcm(x).peak < 0.001 ||
    at < 0.15 ||
    at > 1.85
  )
    return null;
  if (second(t) && (!y || y.length !== x.length || inspectPcm(y).peak < 0.001))
    return null;
  if (t === "EQ" || t === "Nén" || t === "Reverb" || t === "Delay")
    return exercise(t, "Nhạc cụ", false, x);
  const a = x.slice(),
    b = x.slice();
  let low = 0;
  const alpha = 1 - Math.exp((-2 * Math.PI * 4200) / 48000);
  for (let i = 0; i < x.length; i++) {
    const distance = i / 48000 - at;
    const weight = Math.max(
      0,
      Math.min(1, (0.11 - Math.abs(distance)) / 0.025),
    );
    low += alpha * (x[i] - low);
    if (t === "Giảm xì") b[i] -= (x[i] - low) * 0.82 * weight;
    else if (t === "Hơi thở" || t === "Dọn nền")
      b[i] *= 1 - weight * (t === "Hơi thở" ? 0.6 : 0.9);
    else if (t === "Nhân đôi") b[i] += (x[i - 1056] ?? 0) * 0.45;
    else if (y) {
      if (t === "Ghép lượt") {
        const mix = Math.min(1, Math.max(0, 0.5 + distance / 0.03));
        b[i] = x[i] * (1 - mix) + y[i] * mix;
      } else if (t === "Lớp giọng" || t === "Bè hòa âm") b[i] += y[i] * 0.42;
      else b[i] = y[i];
    }
  }
  const scale = 0.85 / Math.max(0.85, inspectPcm(a).peak, inspectPcm(b).peak);
  for (let i = 0; i < a.length; i++) {
    a[i] *= scale;
    b[i] *= scale;
  }
  return [
    { rate: 48000, channels: [a] },
    { rate: 48000, channels: [b] },
  ];
}
export async function localVoice(file: File) {
  if (!/\.wav$/i.test(file.name) || file.size > 12 * 1024 * 1024) throw Error();
  const bytes = await file.arrayBuffer();
  const signature = new TextDecoder().decode(bytes.slice(0, 12));
  if (!signature.startsWith("RIFF") || !signature.endsWith("WAVE"))
    throw Error();
  const decoder = new OfflineAudioContext(1, 96000, 48000);
  const buffer = await decoder.decodeAudioData(bytes);
  if (buffer.duration < 2 || buffer.numberOfChannels > 2) throw Error();
  const x = buffer.getChannelData(0).slice(0, 96000);
  if (buffer.numberOfChannels === 2) {
    const right = buffer.getChannelData(1);
    for (let i = 0; i < x.length; i++) x[i] = (x[i] + right[i]) / 2;
  }
  if (inspectPcm(x).peak < 0.001) throw Error();
  return x;
}
