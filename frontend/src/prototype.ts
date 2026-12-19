import { move, type Library, type Store } from "./score";
const target = {
  ppq: 2400,
  bpm: 100,
  beats: 4,
  unit: 4,
  notes: [0, 2400, 4800, 7200].map((tick, i) => ({
    tick,
    pitch: i % 2 ? 39 : 36,
    length: 480,
    velocity: 100,
    track: i % 2 ? "Clap" : "Kick",
  })),
};
const data: Library = {
  target,
  draft: { score: move(target, 3, 7800), revision: 0, step: 0 },
  results: [],
  lessons: [
    {
      id: "pulse",
      title: "Giữ phách",
      prerequisites: [],
      objective: "Đếm bốn phách",
    },
    {
      id: "midi_edit",
      title: "Sửa tiếng clap vào trễ",
      prerequisites: ["pulse"],
      objective: "Đặt clap ở phách 2 và 4",
    },
  ],
};
export const prototype: Store = {
  async load() {
    return data;
  },
  async save(d) {
    data.draft = { ...d, revision: d.revision + 1 };
    return data.draft;
  },
  async submit(_, d) {
    const diff = (d.score.notes[3].tick - 7200) / 4;
    const result = {
      revision:d.revision+1,
      message: diff
        ? "Clap thứ hai " +
          (diff > 0 ? "trễ " : "sớm ") +
          Math.abs(diff) +
          " ms. Dịch sang " +
          (diff > 0 ? "trái" : "phải") +
          " rồi nghe lại."
        : "Clap trùng phách 2 và 4.",
      passed: !diff,
      score: d.score,
    };
    data.results.unshift(result);
    return result;
  },
};
