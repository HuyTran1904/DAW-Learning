import type { Project } from "./models";

export type StudioViewMode = "hub" | "daw";
export type StudioDockTab = "rack" | "mixer" | "roll" | "proq";
export type PlaylistTool = "draw" | "erase" | "mute";
export type StudioTrackId = "Kick" | "Clap" | "HiHat" | "Bass" | "Rhodes";

export interface TrackChannelState {
  drive: number;
  filter: number;
  tone: number;
  reverb: number;
  hi: number;
  mid: number;
  pan: number;
  eqOn: boolean;
}

export interface ProQBand {
  id: string;
  label: string;
  type: BiquadFilterType;
  freq: number;
  gain: number;
  q: number;
  color: string;
}

export interface OutboardFxState {
  tapeDrive: number;
  compThresh: number;
  compRatio: number;
  compMakeup: number;
  reverbMix: number;
  reverbDecay: number;
}

export interface StudioMeterSnapshot {
  playing: boolean;
  label: string;
  position: number;
  peakL: number;
  peakR: number;
  rmsDb: number | null;
  truePeakDb: number | null;
  lufsApprox: number | null;
  phaseCorr: number | null;
  gainReductionDb: number;
  laneLevels: [number, number, number, number, number];
  freqBins: Uint8Array;
  waveL: Float32Array;
  waveR: Float32Array;
}

export interface MissionCheckItem {
  id: string;
  label: string;
  done: boolean;
}

export const STUDIO_TASKS: readonly [string, string, string, string][] = [
  [
    "clap",
    "Đặt clap vào phách 2 và 4",
    "Tắt bước 14, bật bước 13. Trong Channel Rack của FL Studio, đếm từ 1 và đối chiếu các ô 5 và 13.",
    "Đặt clap phách 2 & 4",
  ],
  [
    "split",
    "Tách hi-hat khỏi pattern Clap",
    "Tách HiHat rồi nghe từng bè. Trong FL Studio, đặt pattern hi-hat riêng song song với clap trên Playlist.",
    "Tách HiHat thành Pattern riêng",
  ],
  [
    "mute",
    "Tìm tiếng bị tắt",
    "Nghe riêng từng bè, tìm mute trên Clap và bật lại. Kiểm tra cả Playlist và Mixer trong FL Studio.",
    "Mở lại kênh Clap bị Mute",
  ],
  [
    "bass",
    "Sửa đuôi bass",
    "Mở Piano Roll, đổi độ dài nốt La đầu thành 2400 tick. Trong FL Studio, kéo cạnh phải về phách 2.",
    "Chỉnh độ dài bass 2400 tick",
  ],
  [
    "arrange",
    "Phối bốn ô nhịp",
    "Đặt Clap ở ô 1–3. Nhân bản pattern, thêm Kick ở bước 16 và đặt bản mới ở ô 4. Trong FL Studio, dùng Playlist ở chế độ SONG.",
    "Phối bố cục 4 ô nhịp",
  ],
  [
    "free",
    "Tự luyện",
    "Tạo pattern, đặt clip và thử nghe ở PAT rồi SONG.",
    "Tự do soạn & trộn nhạc",
  ],
] as const;

export const TRACK_META: Record<
  StudioTrackId,
  { code: string; name: string; color: string; tint: string; rhodes?: boolean }
> = {
  Kick: {
    code: "T1",
    name: "Kick",
    color: "#E5C17A",
    tint: "rgba(229, 193, 122, 0.16)",
  },
  Clap: {
    code: "T2",
    name: "Clap",
    color: "#F59E0B",
    tint: "rgba(245, 158, 11, 0.16)",
  },
  HiHat: {
    code: "T3",
    name: "HiHat",
    color: "#38BDF8",
    tint: "rgba(56, 189, 248, 0.16)",
  },
  Bass: {
    code: "T4",
    name: "Bass 808",
    color: "#A78BFA",
    tint: "rgba(167, 139, 250, 0.16)",
  },
  Rhodes: {
    code: "T5",
    name: "Rhodes",
    color: "#34D399",
    tint: "rgba(52, 211, 153, 0.16)",
    rhodes: true,
  },
};

export const RHODES_BAR_CHORDS = [
  { label: "Hợp âm · Cm9", notes: [48, 55, 58, 62, 63] },
  { label: "Hợp âm · Abmaj7", notes: [44, 51, 55, 60] },
  { label: "Hợp âm · Fm9", notes: [41, 48, 51, 55, 56] },
  { label: "Hợp âm · G7alt", notes: [43, 47, 53, 56, 61] },
] as const;

export const DEFAULT_PROQ_BANDS: ProQBand[] = [
  {
    id: "low",
    label: "Sub / Bass",
    type: "lowshelf",
    freq: 95,
    gain: 1.5,
    q: 0.8,
    color: "#E5C17A",
  },
  {
    id: "lmid",
    label: "Low-Mid",
    type: "peaking",
    freq: 310,
    gain: -2.0,
    q: 1.4,
    color: "#F59E0B",
  },
  {
    id: "pres",
    label: "Presence",
    type: "peaking",
    freq: 2800,
    gain: 2.2,
    q: 1.2,
    color: "#38BDF8",
  },
  {
    id: "air",
    label: "Air",
    type: "highshelf",
    freq: 10500,
    gain: 1.8,
    q: 0.7,
    color: "#A78BFA",
  },
];

export const DEFAULT_OUTBOARD: OutboardFxState = {
  tapeDrive: 18,
  compThresh: -16,
  compRatio: 4,
  compMakeup: 1.5,
  reverbMix: 22,
  reverbDecay: 1.4,
};

export function createInitialTrackStates(): Record<
  StudioTrackId,
  TrackChannelState
> {
  return {
    Kick: {
      drive: 16,
      filter: 84,
      tone: 56,
      reverb: 8,
      hi: 1,
      mid: -1,
      pan: 0,
      eqOn: true,
    },
    Clap: {
      drive: 14,
      filter: 78,
      tone: 62,
      reverb: 28,
      hi: 2,
      mid: 0,
      pan: 4,
      eqOn: true,
    },
    HiHat: {
      drive: 10,
      filter: 92,
      tone: 74,
      reverb: 18,
      hi: 3,
      mid: -2,
      pan: -14,
      eqOn: true,
    },
    Bass: {
      drive: 24,
      filter: 64,
      tone: 48,
      reverb: 6,
      hi: -2,
      mid: 1,
      pan: 0,
      eqOn: true,
    },
    Rhodes: {
      drive: 12,
      filter: 76,
      tone: 58,
      reverb: 34,
      hi: 1,
      mid: 0,
      pan: 10,
      eqOn: true,
    },
  };
}

export function createEmptyMeterSnapshot(): StudioMeterSnapshot {
  return {
    playing: false,
    label: "",
    position: 0,
    peakL: 0,
    peakR: 0,
    rmsDb: null,
    truePeakDb: null,
    lufsApprox: null,
    phaseCorr: null,
    gainReductionDb: 0,
    laneLevels: [0, 0, 0, 0, 0],
    freqBins: new Uint8Array(128),
    waveL: new Float32Array(256),
    waveR: new Float32Array(256),
  };
}

export function evaluateMissionChecklist(
  taskKey: string,
  project: Project,
): MissionCheckItem[] {
  const activeNotes = project.patterns[project.active]?.score.notes ?? [];
  const allNotes = project.patterns.flatMap((p) => p.score.notes);

  if (taskKey === "clap") {
    const claps = activeNotes.filter((n) => n.track === "Clap");
    const hasStep5 = claps.some((n) => n.tick === 2400);
    const hasStep13 = claps.some((n) => n.tick === 7200);
    const noStep14 = !claps.some((n) => n.tick === 7800);
    return [
      { id: "c1", label: "Bước 5 = Phách 2", done: hasStep5 },
      { id: "c2", label: "Bước 13 = Phách 4", done: hasStep13 },
      { id: "c3", label: "Không lệch ở bước 14", done: noStep14 },
    ];
  }
  if (taskKey === "split") {
    const hihatOnlyPattern = project.patterns.some(
      (p) =>
        p.score.notes.length > 0 &&
        p.score.notes.every((n) => n.track === "HiHat"),
    );
    const baseWithoutHiHat = project.patterns.some(
      (p) =>
        p.score.notes.some((n) => n.track === "Clap") &&
        !p.score.notes.some((n) => n.track === "HiHat"),
    );
    return [
      { id: "s1", label: "Có Pattern HiHat riêng", done: hihatOnlyPattern },
      { id: "s2", label: "Pattern gốc sạch HiHat", done: baseWithoutHiHat },
      {
        id: "s3",
        label: "Đặt từ 2 clip trở lên trên Playlist",
        done: project.clips.length >= 2,
      },
    ];
  }
  if (taskKey === "mute") {
    const clapUnmuted = !project.mixer[1]?.mute;
    const noSoloLock = !project.mixer.some((m) => m.solo);
    const clapAudible = (project.mixer[1]?.volume ?? 0) > 0;
    return [
      { id: "m1", label: "Kênh Clap đã bỏ Mute", done: clapUnmuted },
      { id: "m2", label: "Không khóa Solo lạc kênh", done: noSoloLock },
      { id: "m3", label: "Âm lượng Clap > 0%", done: clapAudible },
    ];
  }
  if (taskKey === "bass") {
    const firstBass = activeNotes.find(
      (n) => n.track === "Bass" && n.tick === 0,
    );
    const hasBass = allNotes.some((n) => n.track === "Bass");
    return [
      { id: "b1", label: "Mở nốt Bass tại tick 0", done: Boolean(firstBass) },
      {
        id: "b2",
        label: "Độ dài nốt La đầu = 2400 tick",
        done: firstBass?.length === 2400,
      },
      {
        id: "b3",
        label: "Giữ gọn không chồng phách",
        done: hasBass && firstBass?.length === 2400,
      },
    ];
  }
  if (taskKey === "arrange") {
    const barsCovered = new Set(project.clips.map((c) => c.bar));
    const hasExtraKick = project.patterns.some((p) =>
      p.score.notes.some((n) => n.track === "Kick" && n.tick === 15 * 600),
    );
    return [
      {
        id: "a1",
        label: "Đủ 4 ô nhịp trên Playlist",
        done: [0, 1, 2, 3].every((b) => barsCovered.has(b)),
      },
      {
        id: "a2",
        label: "Nhân bản ≥ 2 Pattern",
        done: project.patterns.length >= 2,
      },
      { id: "a3", label: "Thêm Kick fill bước 16 ở ô 4", done: hasExtraKick },
    ];
  }
  return [
    { id: "f1", label: "Có nốt trên Channel Rack", done: allNotes.length > 0 },
    {
      id: "f2",
      label: "Đặt clip trên FL Playlist",
      done: project.clips.length > 0,
    },
    {
      id: "f3",
      label: "Sẵn sàng nghe PAT & SONG",
      done: project.patterns.length >= 1,
    },
  ];
}
