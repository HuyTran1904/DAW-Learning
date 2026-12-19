import { move, type Library, type Store } from "./score";
const target: Library["target"] = {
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
  resume: "",
  suggested: [],
  rewards: {
    total: 0,
    streak: 0,
    best: 0,
    awards: [],
    achievements: [],
    days: 0,
    review: null,
    clap_today: false,
    eq_today: 0,
    eq_total: 0,
    eq_correct: 0,
    review_due: false,
  },
  goal: "",
  path: [],
  minutes: 0,
  today: null,
  target,
  draft: { score: move(target, 3, 7800), revision: 0, step: 0 },
  results: [],
  lessons: [
    {
      id: "pulse",
      level: "Cơ bản",
      steps: 0,
      due: false,
      minutes: 10,
      confirmed: false,
      reason: "",
      title: "Giữ phách",
      prerequisites: [],
      objective: "Đếm bốn phách",
    },
    {
      id: "midi_edit",
      level: "Cơ bản",
      steps: 0,
      due: false,
      minutes: 10,
      confirmed: false,
      reason: "",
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
  async submit() {
    throw Error("Test fixture only");
  },
};
