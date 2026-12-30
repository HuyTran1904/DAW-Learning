import type { Notebook, ProjectKey, WorkData, WorkLog } from "./models";
import type { Playback } from "./audio";
import { choose } from "./studyDecision";

export type Kind = ProjectKey["kind"];
export const jobs = {
  beat: { url: "/learn/try", name: "Thử làm nhạc ngay", steps: ["Bốn ô nhịp"] },
  demo: {
    url: "/learn/demo",
    name: "Demo 60–90 giây",
    steps: [
      "Phát triển ý",
      "Tương phản",
      "Kết bài",
      "Xin góp ý",
      "Sửa và chọn",
    ],
  },
  brief: {
    url: "/learn/brief",
    name: "Phối cho ca sĩ · Mô phỏng",
    steps: [
      "Nhận yêu cầu",
      "Báo giá",
      "Chọn hướng",
      "Phản hồi",
      "Thử C và chọn bản giao",
      "Portfolio",
    ],
  },
  free: {
    url: "/studio/free",
    name: "Hợp tác miễn phí · Tự khai",
    steps: ["Ghi mốc hợp tác"],
  },
  paid: {
    url: "/studio/paid",
    name: "Việc trả phí · Tự khai",
    steps: ["Ghi mốc công việc"],
  },
};
export function idea(): WorkData {
  return { stage: 0, pads: [0, 1, 0, 1], answers: [], waves: [] };
}
export function groove(pads: WorkData["pads"]): Playback {
  const notes: Playback["notes"] = [];
  for (let step = 0; step < 16; step++) {
    const tick = step * 480;
    if (step % 2 === 0)
      notes.push({ tick, track: "Kick", pitch: 36, length: 240, velocity: 88 });
    if (step < 12 ? step % 2 === 1 : pads[step - 12])
      notes.push({ tick, track: "Clap", pitch: 39, length: 240, velocity: 85 });
    notes.push({
      tick: tick + 240,
      track: "HiHat",
      pitch: 42,
      length: 120,
      velocity: 48,
    });
  }
  return { notes, bpm: 100, ppq: 480, beats: 16, unit: 4 };
}

export function selected(kind?: Kind): ProjectKey | undefined {
  try {
    const k = JSON.parse(
      localStorage.getItem("project16." + (kind ?? "current")) || "null",
    );
    if (
      k &&
      Object.hasOwn(jobs, k.kind) &&
      (!kind || k.kind === kind) &&
      typeof k.profile === "string" &&
      typeof k.project === "string"
    )
      return k;
  } catch {
    /* Names are optional browser shortcuts. */
  }
}
export function activate(key: ProjectKey) {
  choose("");
  try {
    for (const name of [key.kind, "current"])
      localStorage.setItem("project16." + name, JSON.stringify(key));
    return true;
  } catch {
    return false;
  }
}
export function park() {
  choose("");
  try {
    localStorage.removeItem("project16.current");
  } catch {
    /* optional */
  }
}
export const bookOf = ({ profile, project }: Notebook) => ({
  profile,
  project,
});
export const sameBook = (a: Notebook | undefined, b: Notebook) =>
  a?.profile === b.profile && a.project === b.project;
export type Fields = Record<string, string>;
export const answers = (data: WorkData): Fields =>
  Object.fromEntries(data.answers.map((a) => [a.key, a.value]));
export function withFields(data: WorkData, patch: Fields): WorkData {
  return {
    ...data,
    answers: Object.entries({ ...answers(data), ...patch })
      .filter(([, value]) => value !== "")
      .map(([key, value]) => ({ key, value })),
  };
}
export type Desk = {
  data: WorkData;
  log?: WorkLog;
  dirty: boolean;
  busy: boolean;
  reading: boolean;
  setDelivery: (busy: boolean) => void;
  deliveryBusy: boolean;
  measuring: (value: boolean) => void;
  change: (next: WorkData) => void;
  save: (next: WorkData) => void;
};
export const present = (values: Fields, ...keys: string[]) =>
  keys.every((k) => !!values[k]?.trim());
