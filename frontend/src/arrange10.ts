import type { Note } from "./models";
import type { Playback } from "./audio";

export const tracks = ["Kick", "Clap", "HiHat", "Bass", "Piano"] as const;
export type Track = (typeof tracks)[number];
type Style = [
  number,
  string,
  string,
  string,
  number[],
  number[],
  number[],
  number,
  number,
  string,
];
// Tempo, kit, keys, bass, kick/clap/chord positions in sixteenths, swing in ticks, chord order, listening target.
export const arrangements: Record<string, Style> = {
  Pop: [
    110,
    "Pop",
    "Grand Piano",
    "Finger Bass",
    [0, 6, 8, 11],
    [4, 12],
    [0, 6, 12],
    0,
    0,
    "Nghe hợp âm vào cùng cú kick thứ hai. Thử bỏ cú này để so lực đẩy.",
  ],
  "Modern Pop": [
    104,
    "Pop",
    "Synth Keys",
    "Synth Bass",
    [0, 7, 10],
    [4, 12],
    [2, 6, 10, 14],
    0,
    1,
    "Phím đáp vào chỗ trống giữa các phách. Giữ nhịp bằng chân khi tắt kick.",
  ],
  "V-Pop": [
    94,
    "V-Pop",
    "Soft Piano",
    "Warm R&B Bass",
    [0, 8, 11],
    [4, 12],
    [0, 10],
    0,
    2,
    "Nghe khoảng thưa giữa hai cụm phím. Viết một câu ngắn vừa chỗ trống rồi thử bỏ nốt cuối.",
  ],
  "R&B": [
    84,
    "R&B",
    "Electric Piano",
    "Warm R&B Bass",
    [0, 7, 10],
    [4, 12],
    [1, 7, 12],
    18,
    1,
    "Đếm nhịp khi hợp âm đi sau đầu ô. So điểm tựa của bass với phím.",
  ],
  "Neo-Soul": [
    78,
    "Neo-Soul",
    "Vintage Electric Piano",
    "Finger Bass",
    [0, 5, 10, 15],
    [4, 12],
    [0, 7, 11],
    25,
    3,
    "Nghe bè trên nối qua lần đổi bass. Thử giữ một nốt chung, kiểm chỗ nốt đó cọ với bè trong.",
  ],
  Ballad: [
    72,
    "Ballad",
    "Grand Piano",
    "Acoustic Bass",
    [0, 10],
    [4, 12],
    [0, 8],
    0,
    2,
    "So độ dài đuôi đàn với bước vào tiếp theo. Thử rút hợp âm cuối một phách.",
  ],
  Jazz: [
    126,
    "Acoustic",
    "Upright Piano",
    "Acoustic Bass",
    [0, 8],
    [4, 12],
    [2, 7, 10],
    35,
    3,
    "Nghe hai nhát đệm lệch trọng âm. Đây là bài đệm đảo phách, tự thử cách lơi khác với swing mười sáu.",
  ],
  "Lo-fi": [
    80,
    "Lo-fi",
    "Lo-fi Keys",
    "Pick Bass",
    [0, 6, 9],
    [4, 12],
    [0, 9],
    28,
    1,
    "Giữ mốc clap để nghe độ trễ của các bước lẻ. Thử chuyển về lưới thẳng.",
  ],
  "Hip-Hop": [
    92,
    "Hip-Hop",
    "Electric Piano",
    "Sub Bass",
    [0, 3, 7, 10],
    [4, 12],
    [0, 6],
    21,
    0,
    "Tìm cú kick ngay trước clap đầu. Tắt riêng bass và kiểm xem cú còn nổi.",
  ],
  Trap: [
    142,
    "Trap",
    "Music Box",
    "808 Bass",
    [0, 6, 11, 14],
    [8],
    [0, 7, 10],
    0,
    1,
    "Đếm clap nửa nhịp ở phách 3. Kiểm đuôi trầm ngay trước cú kick tiếp.",
  ],
  EDM: [
    128,
    "EDM",
    "Synth Keys",
    "Synth Bass",
    [0, 4, 8, 12],
    [4, 12],
    [2, 6, 10, 14],
    0,
    2,
    "So lớp nhấn đều với phím ở nửa sau phách. Giữ chỗ cho đầu kick.",
  ],
  House: [
    124,
    "House",
    "Organ",
    "Pluck Bass",
    [0, 4, 8, 12],
    [4, 12],
    [2, 6, 11, 14],
    11,
    3,
    "Nghe phím trước clap thứ hai, đếm bốn cú kick để giữ mốc.",
  ],
  "Future Bass": [
    150,
    "EDM",
    "Synth Keys",
    "Reese Bass",
    [0, 7, 12],
    [8],
    [0, 3, 9, 12],
    0,
    0,
    "Tìm khoảng ngừng của khối hợp âm sát clap. Thử kéo dài rồi so độ rõ nhịp.",
  ],
  Funk: [
    108,
    "Acoustic",
    "Vintage Electric Piano",
    "Pick Bass",
    [0, 3, 6, 10, 13],
    [4, 12],
    [2, 5, 7, 11, 14],
    9,
    3,
    "Nghe những khe mà hai bè không cùng đánh. Thử nhấn khác nhau ở hai hợp âm cuối.",
  ],
  Acoustic: [
    98,
    "Acoustic",
    "Upright Piano",
    "Acoustic Bass",
    [0, 8, 14],
    [4, 12],
    [0, 6, 8, 14],
    0,
    2,
    "Tìm cụm đáp trước vạch ô. Thử bỏ nhịp cuối xem điểm nghỉ có rõ hơn không.",
  ],
  Cinematic: [
    76,
    "Ballad",
    "Grand Piano",
    "Sub Bass",
    [0, 10],
    [12],
    [0, 12],
    0,
    1,
    "Theo dõi thay đổi mật độ ở phần mở. Tắt sub để nghe ảnh hưởng đến cảm giác trọng lượng.",
  ],
  Ambient: [
    66,
    "Lo-fi",
    "Soft Piano",
    "Warm R&B Bass",
    [0],
    [12],
    [0],
    0,
    0,
    "Nghe âm tắt trước khi hợp âm đổi. Thử bỏ hẳn trống ở đoạn giữa.",
  ],
};
const chords = [
  ["Am7", 33, [57, 60, 64, 67]],
  ["Fmaj7", 41, [57, 60, 64, 65]],
  ["Cmaj7", 36, [55, 59, 60, 64]],
  ["G6", 43, [55, 59, 62, 64]],
  ["Dm7", 38, [57, 60, 62, 65]],
  ["Em7", 40, [55, 59, 62, 64]],
] as const;
const orders = [
  [0, 1, 2, 3],
  [0, 4, 5, 1],
  [2, 3, 0, 1],
  [4, 3, 2, 0],
];
export const sections = [
  "Mở",
  "Câu chính",
  "Đáp",
  "Mở rộng",
  "Điểm nhấn",
  "Kết",
];
export function arrange(
  style: string,
  bars: number,
): {
  score: Playback;
  symbols: string[];
  kit: string;
  keys: string;
  bass: string;
} {
  const [bpm, kit, keys, bass, kick, clap, stabs, swing, order] =
    arrangements[style];
  const notes: Note[] = [],
    symbols: string[] = [];
  for (let bar = 0; bar < bars; bar++) {
    const verse = bars >= 8 ? Math.floor(bar / 4) : 1;
    const [symbol, root, tones] = chords[orders[order][bar % 4]];
    symbols.push(symbol);
    const intro = verse === 0,
      ending = verse === 5 && bar % 4 >= 2,
      accent = verse >= 3 && !ending;
    function note(
      track: Track,
      step: number,
      pitch: number,
      len: number,
      velocity: number,
    ) {
      const delay = step % 2 ? swing : 0;
      const tick = bar * 1920 + step * 120 + delay;
      notes.push({
        track,
        tick,
        pitch,
        velocity,
        length: Math.min(len * 120 - delay, bar * 1920 + 1920 - tick),
      });
    }
    if (!ending) {
      if (!intro || bar >= 2)
        for (const s of kick) note("Kick", s, 36, 1, s === 0 ? 104 : 85);
      if (!intro) for (const s of clap) note("Clap", s, 39, 1, 82);
      for (let s = 2; s < 16; s += intro ? 8 : accent ? 1 : 2)
        note("HiHat", s, 42, 1, s % 4 === 2 ? 66 : 40);
    }
    if (!intro && !ending) {
      const second = kick.find((s) => s >= 7 && s <= 12);
      note("Bass", 0, root, second ? second - 1 : 12, 94);
      if (second)
        note(
          "Bass",
          second,
          root + (accent ? 12 : 0),
          Math.min(4, 16 - second),
          78,
        );
    }
    if (verse === 2 && bar % 4 === 3) continue;
    for (let j = 0; j < stabs.length; j++) {
      const at = stabs[j];
      if ((intro || ending) && j > 0) break;
      const length =
        intro || ending
          ? 14
          : Math.max(1, (stabs[j + 1] ?? 16) - at - (style === "Funk" ? 2 : 1));
      for (let i = 0; i < tones.length; i++)
        note(
          "Piano",
          at,
          tones[i] + (verse === 4 && i === 3 ? 12 : 0),
          length,
          i === 3 ? 71 : 51,
        );
    }
  }
  return {
    score: { bpm, notes, ppq: 480, beats: 4 * bars, unit: 4, fullTails: true },
    symbols,
    kit,
    keys,
    bass,
  };
}
function variable(n: number) {
  const bytes = [n & 127];
  while ((n >>= 7)) bytes.unshift((n & 127) | 128);
  return bytes;
}
type MidiScore = Pick<Playback, "beats" | "ppq" | "bpm"> & {
  notes: Array<Omit<Note, "track"> & { track: Note["track"] | "Drums" }>;
  meter?: "4/4" | "5/8";
};
export function midi10(score: MidiScore) {
  const tempo = Math.round(60000000 / score.bpm);
  const events = score.notes
    .flatMap((n) => {
      const ch = n.track === "Piano" ? 0 : n.track === "Bass" ? 1 : 9;
      return [
        { tick: n.tick, data: [144 + ch, n.pitch, n.velocity] },
        { tick: n.tick + n.length, data: [128 + ch, n.pitch, 0] },
      ];
    })
    .sort((a, b) => a.tick - b.tick || a.data[0] - b.data[0]);
  const data = [
    0,
    255,
    81,
    3,
    tempo >> 16,
    (tempo >> 8) & 255,
    tempo & 255,
    0,
    255,
    88,
    4,
    score.meter === "5/8" ? 5 : 4,
    score.meter === "5/8" ? 3 : 2,
    24,
    8,
    0,
    193,
    33,
  ];
  let last = 0;
  for (const e of events) {
    data.push(...variable(e.tick - last), ...e.data);
    last = e.tick;
  }
  data.push(...variable(score.beats * score.ppq - last), 255, 47, 0);
  const n = data.length;
  return Uint8Array.from([
    77,
    84,
    104,
    100,
    0,
    0,
    0,
    6,
    0,
    0,
    0,
    1,
    score.ppq >> 8,
    score.ppq & 255,
    77,
    84,
    114,
    107,
    n >>> 24,
    (n >>> 16) & 255,
    (n >>> 8) & 255,
    n & 255,
    ...data,
  ]);
}
