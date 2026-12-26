import { voice, keyboards, basses } from "./voices10";
import { drum } from "./drums10";
import { inspectPcm } from "./pcm10";
import type { Clip } from "./comparison10";
export const trials = {
  EQ: "B hạ vùng 1 kHz. Nghe phần thân mỏng đi. Trong Parametric EQ 2 hạ riêng một band quanh 1 kHz.",
  Nén: "B nén phần vượt ngưỡng. So đầu nốt với đuôi. Trong Fruity Compressor hạ Threshold, giữ Ratio trên 1.",
  "Bão hòa":
    "B uốn mềm đỉnh, thêm hài. Dùng Fruity Soft Clipper trên bản sao, nghe độ dày sau cân mức.",
  "Giới hạn đỉnh":
    "B giới hạn các đỉnh tức thời. Trong Fruity Limiter hạ Ceiling, giữ gain và xem đỉnh sau xử lý.",
  "Độ rộng":
    "B tăng phần khác nhau giữa hai bên. Thử Stereo separation rồi gộp mono để kiểm tâm.",
  Pan: "B nghiêng sang phải. Vặn Pan của kênh, so trên hai loa rồi về giữa.",
  Reverb:
    "B có nhiều phản xạ nhỏ nối đuôi. Tăng Wet trong Fruity Reeverb 2, giữ Dry.",
  Delay:
    "B có tiếng lặp sau 250 ms. Đặt Time ở Fruity Delay 3, giữ Feedback thấp.",
  Méo: "B cắt phẳng biên độ, nghe cạnh gắt trên nốt giữ. Vẽ đoạn nằm ngang trên sóng lớn trong WaveShaper, giảm đầu ra trước.",
  "Đầu âm":
    "B giảm 30 ms đầu cú. Tăng Attack của bao âm lượng trên nhạc cụ hỗ trợ rồi nghe đầu nốt.",
  "Che lấp":
    "B thêm lớp gần cao độ nguồn. Trong Piano roll thêm một nốt sát cạnh ở kênh khác rồi tắt riêng lớp mới.",
  "Triệt pha":
    "B đảo cực kênh phải, hai bên mất khi gộp mono. Thử đảo cực một bản sao và cộng với bản gốc cùng mốc.",
  Mono: "B lấy trung bình trái và phải. Trên Mixer thử gộp stereo rồi so sự thay đổi ở âm giữa.",
  "Mức giọng":
    "B hạ WAV giọng riêng bạn chọn, giữ nguyên nền. Thử hạ fader giọng trong Mixer rồi kiểm độ rõ chữ.",
  "Kick và bass":
    "B hạ riêng bass. Trên Mixer so phần đầu kick khi bật và tắt bass, giữ nguyên kênh kick.",
  Groove:
    "B đẩy sớm cú thứ ba. Trong Piano roll dịch riêng một nốt ra trước lưới và giữ nguyên lực.",
  Swing:
    "B trì hoãn các nốt xen kẽ. Thử núm Swing rồi kiểm bước nào lệch khỏi lưới.",
  "Lực gõ":
    "B giảm velocity cú thứ hai và thứ tư. So cột Velocity trong Piano roll với các cú còn lại.",
  "Thời điểm":
    "B làm trễ toàn bộ bè thử so với click. Dời mọi nốt trong bè sang phải cùng lượng rồi so.",
  "Thế hợp âm":
    "B chuyển nốt giữa của hợp âm lên một quãng tám. Trong Piano roll dời đúng một nốt, giữ nốt trầm.",
  "Độ động":
    "B tăng dần mức từ nhỏ tới mức gốc. Vẽ hai điểm Automation Clip trên núm âm lượng.",
  Sidechain:
    "B hạ bass theo nhịp kick, sau đó hồi mức. Chọn kick làm đầu vào SIDECHAIN ở COMP của Fruity Limiter trên bass.",
} as const;
export type Trial = keyof typeof trials;
export const preserve = (t: Trial) =>
  [
    "Mức giọng",
    "Kick và bass",
    "Nén",
    "Giới hạn đỉnh",
    "Độ động",
    "Lực gõ",
    "Sidechain",
    "Triệt pha",
    "Mono",
  ].includes(t);
export type Context = "Tín hiệu" | "Nhạc cụ" | "Cùng nền";
const rate = 48000,
  frames = rate * 2;
const empty = () => new Float32Array(frames);
function add(
  out: Float32Array,
  input: Float32Array,
  start: number,
  gain: number,
) {
  for (let i = 0; i < input.length && i + start < out.length; i++)
    out[i + start] += gain * input[i];
}
function sources(
  trial: Trial,
  context: Context,
  b: number,
  vocal?: Float32Array,
) {
  const main = empty(),
    bed = empty();
  const tone =
    context === "Tín hiệu"
      ? keyboards["Sine · tín hiệu chuẩn"]
      : keyboards["Grand Piano"];
  const kick = drum(0, rate),
    hat = drum(3, rate),
    snare = drum(1, rate);
  const rhythm = ["Swing", "Groove", "Thời điểm", "Lực gõ"].includes(trial);
  const low = ["Kick và bass", "Sidechain"].includes(trial);
  if (trial === "Mức giọng") {
    if (!vocal || vocal.length !== frames || inspectPcm(vocal).peak < 0.001)
      throw Error("Cần giọng có tín hiệu trong hai giây đầu");
    add(main, vocal, 0, 0.45 * (1 - b * 0.64));
  } else if (vocal) {
    add(main, vocal, 0, 0.65);
  } else if (low) {
    const bass = voice(basses["Finger Bass"], 36, 108, rate, rate);
    for (const i of [0, rate])
      add(main, bass, i, trial === "Kick và bass" ? 1 - b * 0.64 : 1);
  } else if (rhythm) {
    for (let i = 0; i < 8; i++) {
      const shift =
        trial === "Swing" && i % 2
          ? 0.065
          : trial === "Groove" && i === 2
            ? -0.04
            : trial === "Thời điểm"
              ? 0.05
              : 0;
      const force =
        trial === "Lực gõ" && (i === 1 || i === 3) ? 1 - b * 0.65 : 1;
      add(
        main,
        drum(3, rate, undefined, force),
        Math.round((i * 0.25 + shift * b) * rate),
        0.55,
      );
    }
  } else {
    const notes = trial === "Thế hợp âm" ? [60, b ? 76 : 64, 67] : [71];
    for (const n of notes)
      add(main, voice(tone, n, 105, rate * 1.3, rate), 0, 0.75);
    if (trial === "Che lấp")
      add(main, voice(tone, 72, 98, rate * 1.3, rate), 0, 0.72 * b);
  }
  if (context === "Cùng nền" || low || rhythm || trial === "Mức giọng") {
    for (let i = 0; i < 4; i++) {
      const at = (i * rate) / 2;
      add(bed, kick, at, 0.23);
      if (context === "Cùng nền" && !rhythm) {
        add(bed, hat, at + rate / 4, 0.16);
        if (i % 2) add(bed, snare, at, 0.13);
      }
    }
    if (context === "Cùng nền" && !low)
      add(bed, voice(basses["Finger Bass"], 36, 95, rate * 1.7, rate), 0, 0.26);
  }
  return { main, bed };
}
function render(t: Trial, c: Context, b: number, vocal?: Float32Array): Clip {
  const { main: x, bed } = sources(t, c, b, vocal);
  const l = empty(),
    r = empty();
  let energy = 0;
  const w = (2 * Math.PI * 1000) / rate,
    alpha = Math.sin(w) / 2;
  const taps = [
    0.021, 0.034, 0.055, 0.074, 0.091, 0.126, 0.166, 0.219, 0.266, 0.352, 0.431,
    0.528, 0.613,
  ];
  const band = empty();
  for (let i = 0; i < frames; i++) {
    const a = x[i];
    let y = a;
    if (t === "EQ") {
      band[i] =
        (alpha * (a - (x[i - 2] || 0)) +
          2 * Math.cos(w) * (band[i - 1] || 0) -
          (1 - alpha) * (band[i - 2] || 0)) /
        (1 + alpha);
      y -= 0.84 * b * band[i];
    }
    if (t === "Nén") {
      energy += (Math.abs(a) - energy) * (Math.abs(a) > energy ? 0.02 : 0.0004);
      y *= Math.max(1, energy / 0.025) ** (-0.8 * b);
    }
    if (t === "Bão hòa" && b) y = Math.tanh((6 + 14 * b) * a) / (6 + 14 * b);
    if (t === "Méo" && b) {
      const cap = 0.085 - 0.061 * b;
      y = Math.max(-cap, Math.min(cap, a));
    }
    if (t === "Giới hạn đỉnh" && b) {
      const cap = 0.09 - 0.056 * b;
      energy = Math.max(Math.abs(a), energy * 0.99955);
      y *= Math.min(1, cap / Math.max(1e-7, energy));
    }
    if (t === "Reverb" && b)
      for (let k = 0; k < taps.length; k++)
        y +=
          b *
          0.19 *
          Math.exp(-4 * taps[k]) *
          (x[i - Math.round(taps[k] * rate)] || 0);
    if (t === "Delay" && b)
      y += b * (0.55 * (x[i - 12000] || 0) + 0.24 * (x[i - 24000] || 0));
    if (t === "Đầu âm" && i < 1440) y *= 1 - b * (1 - i / 1440);
    if (t === "Độ động") y *= 1 - b * 0.87 * (1 - i / frames);
    if (t === "Sidechain") y *= 1 - b * 0.85 * Math.exp(-(i % 24000) / 3400);
    const side =
      t === "Mono" || t === "Độ rộng"
        ? (t === "Mono" ? 1 - b : b) * 0.65 * (x[i - 353] || 0)
        : 0;
    l[i] = bed[i] + (t === "Pan" ? Math.cos(b * 1.2) * y : y + side);
    r[i] = bed[i] + (t === "Triệt pha" && b ? -y : y - side);
  }
  return { channels: [l, r], rate };
}
export function exercise(
  t: Trial,
  c: Context,
  subtle: boolean,
  vocal?: Float32Array,
): [Clip, Clip] {
  const pair: [Clip, Clip] = [
    render(t, c, 0, vocal),
    render(t, c, subtle ? 0.36 : 1, vocal),
  ];
  const peak = Math.max(
    ...pair.flatMap((p) => p.channels.map((ch) => inspectPcm(ch).peak)),
  );
  if (peak > 0.9)
    for (const p of pair)
      for (const ch of p.channels)
        for (let i = 0; i < frames; i++) ch[i] *= 0.9 / peak;
  return pair;
}
