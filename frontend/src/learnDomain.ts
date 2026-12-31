import type { Lesson, UnitCard } from "./models";

export type SkillDomain = "dsp" | "rhythm" | "harmony" | "mix";
export type GenreFilterId = "all" | "vpop" | "rnb" | "trap" | "ballad";
export type LearnViewMode = "map" | "list";

export const DOMAIN_META: Record<
  SkillDomain,
  { label: string; shortLabel: string }
> = {
  dsp: { label: "Tín hiệu & DSP", shortLabel: "DSP" },
  rhythm: { label: "Nhịp & Groove", shortLabel: "Nhịp" },
  harmony: { label: "Hòa thanh & Phối khí", shortLabel: "Hòa thanh" },
  mix: { label: "Mix & Master", shortLabel: "Mix" },
};

export const TIER_NAMES = [
  "TẦNG 1 · CƠ BẢN",
  "TẦNG 2 · NỀN TẢNG",
  "TẦNG 3 · TRUNG CẤP",
  "TẦNG 4 · BẢN PHỐI",
  "TẦNG 5 · CHUYÊN SÂU",
  "TẦNG 6 · HOÀN THIỆN",
] as const;

export const GENRE_FILTERS: {
  id: GenreFilterId;
  label: string;
  keywords: RegExp;
}[] = [
  { id: "all", label: "Tất cả", keywords: /.*/ },
  {
    id: "vpop",
    label: "Pop / V-Pop",
    keywords:
      /signal|gain|eq|comp|vocal|hook|arrange|pop|chorus|mix|master|stereo|pan|reverb|demo|level|routing/i,
  },
  {
    id: "rnb",
    label: "R&B / Neo-Soul",
    keywords:
      /groove|triad|chord|harm|voic|piano|pocket|swing|rnb|vocal|delay|reverb|bass|seventh|key|reharm/i,
  },
  {
    id: "trap",
    label: "Melodic Trap",
    keywords:
      /midi|beat|drum|groove|808|bass|sub|kick|sidechain|clip|limit|trap|low|pulse|sound|synth/i,
  },
  {
    id: "ballad",
    label: "Pop Ballad",
    keywords:
      /piano|triad|chord|melod|dynamic|vocal|reverb|ballad|arrange|tempo|reading|key|balance/i,
  },
];

export function classifySkillDomain(lesson: Lesson): SkillDomain {
  const idAndTitle = `${lesson.id} ${lesson.title}`.toLowerCase();
  const hay = `${idAndTitle} ${lesson.objective}`.toLowerCase();

  if (
    /signal_flow|gain_staging|spectrum|midi_edit|routing|sound_design|vocal_comp|vocal_edit|tín hiệu|phổ tần|thu âm|micro|input/.test(
      idAndTitle,
    )
  ) {
    return "dsp";
  }
  if (
    /pulse|groove|drum|beat|808|pocket|swing|perc|rhythm|tempo|timing|nhịp|phách|trống/.test(
      hay,
    ) &&
    !/vocal_edit/.test(lesson.id)
  ) {
    return "rhythm";
  }
  if (
    /triad|voice_leading|keys|reading|seventh|band_keys|melody|reharm|arrangement|chord|harmony|hợp âm|hòa thanh|giai điệu|khuông nhạc|quãng|âm giai|phối đoạn/.test(
      hay,
    )
  ) {
    return "harmony";
  }
  if (
    /level_balance|^eq$|_eq|eq_|compression|reverb|delay|stereo|pan|mastering|true_peak|limit|lufs|clip|bus_comp|demo_qc|cân bằng âm lượng|eq trong bản phối|nén|không gian|master/.test(
      idAndTitle,
    )
  ) {
    return "mix";
  }
  return "dsp";
}

export function matchingGenresForLesson(lesson: Lesson): string[] {
  const text = `${lesson.id} ${lesson.title} ${lesson.objective} ${lesson.level}`;
  const matched = GENRE_FILTERS.filter(
    (g) => g.id !== "all" && g.keywords.test(text),
  ).map((g) => g.label);
  return matched.length ? matched : ["Pop / V-Pop", "R&B / Neo-Soul"];
}

export function lessonMatchesGenre(
  lesson: Lesson,
  genre: GenreFilterId,
): boolean {
  if (genre === "all") return true;
  const entry = GENRE_FILTERS.find((g) => g.id === genre);
  if (!entry) return true;
  return entry.keywords.test(
    `${lesson.id} ${lesson.title} ${lesson.objective} ${lesson.level}`,
  );
}

export type PatchCardPlacement = {
  lesson: Lesson;
  code: string;
  domain: SkillDomain;
  tierIndex: number;
  rowIndex: number;
  x: number;
  y: number;
};

export type PatchCableEdge = {
  key: string;
  from: string;
  to: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  flow: "idle" | "incoming" | "outgoing";
};

export const PATCH_CARD_W = 198;
export const PATCH_CARD_H = 96;
export const PATCH_COL_GAP = 44;
export const PATCH_ROW_GAP = 16;
export const PATCH_PAD_X = 16;
export const PATCH_HEADER_H = 40;
export const PATCH_PAD_BOTTOM = 20;

export function buildPatchBayGraph(
  lessons: Lesson[],
  allLessons: Lesson[],
  focusId: string,
  genre: GenreFilterId,
) {
  const codeMap = new Map<string, string>();
  allLessons.forEach((l, idx) => {
    codeMap.set(l.id, String(idx + 1).padStart(2, "0"));
  });

  const byId = new Map(lessons.map((l) => [l.id, l]));
  const depthMemo = new Map<string, number>();
  const visiting = new Set<string>();

  function getDepth(id: string): number {
    if (depthMemo.has(id)) return depthMemo.get(id)!;
    if (visiting.has(id)) return 0;
    visiting.add(id);
    const item = byId.get(id);
    let d = 0;
    if (item?.prerequisites?.length) {
      for (const p of item.prerequisites) {
        if (byId.has(p)) d = Math.max(d, getDepth(p) + 1);
      }
    }
    visiting.delete(id);
    const clamped = Math.min(5, d);
    depthMemo.set(id, clamped);
    return clamped;
  }

  const rawCols: Lesson[][] = Array.from({ length: 6 }, () => []);
  for (const l of lessons) {
    rawCols[getDepth(l.id)].push(l);
  }

  const columns: {
    tierIndex: number;
    title: string;
    lessons: Lesson[];
    doneCount: number;
    x: number;
  }[] = [];

  let activeColIdx = 0;
  rawCols.forEach((colItems, tierIdx) => {
    if (!colItems.length) return;
    const x = PATCH_PAD_X + activeColIdx * (PATCH_CARD_W + PATCH_COL_GAP);
    columns.push({
      tierIndex: tierIdx,
      title: TIER_NAMES[tierIdx] || `TẦNG ${tierIdx + 1}`,
      lessons: colItems,
      doneCount: colItems.filter((l) => l.steps >= 3).length,
      x,
    });
    activeColIdx += 1;
  });

  const placements = new Map<string, PatchCardPlacement>();
  let maxRows = 1;
  columns.forEach((col) => {
    maxRows = Math.max(maxRows, col.lessons.length);
    col.lessons.forEach((lesson, rowIdx) => {
      const y = PATCH_HEADER_H + rowIdx * (PATCH_CARD_H + PATCH_ROW_GAP);
      placements.set(lesson.id, {
        lesson,
        code: codeMap.get(lesson.id) || "01",
        domain: classifySkillDomain(lesson),
        tierIndex: col.tierIndex,
        rowIndex: rowIdx,
        x: col.x,
        y,
      });
    });
  });

  const boardWidth = Math.max(
    720,
    PATCH_PAD_X * 2 +
      Math.max(1, columns.length) * PATCH_CARD_W +
      Math.max(0, columns.length - 1) * PATCH_COL_GAP,
  );
  const boardHeight = Math.max(
    420,
    PATCH_HEADER_H +
      maxRows * PATCH_CARD_H +
      Math.max(0, maxRows - 1) * PATCH_ROW_GAP +
      PATCH_PAD_BOTTOM,
  );

  // Build upstream (ancestors -> Cyan) and downstream (descendants -> Champagne) sets for focusId
  const childrenMap = new Map<string, string[]>();
  for (const l of lessons) {
    for (const p of l.prerequisites) {
      if (!byId.has(p)) continue;
      const list = childrenMap.get(p) || [];
      list.push(l.id);
      childrenMap.set(p, list);
    }
  }

  const upstreamNodes = new Set<string>();
  const downstreamNodes = new Set<string>();
  const incomingEdgeKeys = new Set<string>();
  const outgoingEdgeKeys = new Set<string>();

  if (focusId && byId.has(focusId)) {
    const walkUp = (id: string) => {
      const node = byId.get(id);
      if (!node) return;
      for (const p of node.prerequisites) {
        if (!byId.has(p)) continue;
        incomingEdgeKeys.add(`${p}->${id}`);
        if (!upstreamNodes.has(p)) {
          upstreamNodes.add(p);
          walkUp(p);
        }
      }
    };
    const walkDownDirectAndNext = (id: string) => {
      const directKids = childrenMap.get(id) || [];
      for (const c of directKids) {
        outgoingEdgeKeys.add(`${id}->${c}`);
        downstreamNodes.add(c);
      }
    };
    walkUp(focusId);
    walkDownDirectAndNext(focusId);
  }

  const relatedIds = new Set<string>();
  if (focusId && byId.has(focusId)) {
    relatedIds.add(focusId);
    upstreamNodes.forEach((id) => relatedIds.add(id));
    downstreamNodes.forEach((id) => relatedIds.add(id));
  }

  const genreMatchedIds = new Set<string>();
  if (genre !== "all") {
    for (const l of lessons) {
      if (lessonMatchesGenre(l, genre)) {
        genreMatchedIds.add(l.id);
      }
    }
  }

  const edges: PatchCableEdge[] = [];
  for (const l of lessons) {
    const target = placements.get(l.id);
    if (!target) continue;
    for (const p of l.prerequisites) {
      const source = placements.get(p);
      if (!source) continue;
      const key = `${p}->${l.id}`;
      const flow: PatchCableEdge["flow"] = incomingEdgeKeys.has(key)
        ? "incoming"
        : outgoingEdgeKeys.has(key)
          ? "outgoing"
          : "idle";
      edges.push({
        key,
        from: p,
        to: l.id,
        x1: source.x + PATCH_CARD_W,
        y1: source.y + PATCH_CARD_H / 2,
        x2: target.x,
        y2: target.y + PATCH_CARD_H / 2,
        flow,
      });
    }
  }

  // Render active cables above idle cables in SVG paint order
  edges.sort((a, b) => (a.flow === "idle" ? 0 : 1) - (b.flow === "idle" ? 0 : 1));

  return {
    codeMap,
    columns,
    placements,
    edges,
    relatedIds,
    genreMatchedIds,
    boardWidth,
    boardHeight,
  };
}

export type Depth91GroupSummary = {
  id: string;
  range: string;
  title: string;
  domain: SkillDomain;
  total: number;
  checked: number;
  firstUnitId: string;
};

export function summarizeDepth91Catalog(
  units: UnitCard[],
  checkedUnitIds: Set<string>,
): Depth91GroupSummary[] {
  const buckets: {
    id: string;
    prefix: RegExp;
    range: string;
    title: string;
    domain: SkillDomain;
    fallbackTotal: number;
    fallbackFirst: string;
  }[] = [
    {
      id: "acoustics",
      prefix: /^[AZ]/i,
      range: "Z01–A08",
      title: "Âm học & Tín hiệu",
      domain: "dsp",
      fallbackTotal: 100,
      fallbackFirst: "Z01.01",
    },
    {
      id: "rhythm",
      prefix: /^[R]/i,
      range: "R01–R05",
      title: "Nhịp & Groove",
      domain: "rhythm",
      fallbackTotal: 60,
      fallbackFirst: "R01.01",
    },
    {
      id: "harmony",
      prefix: /^[IHM]/i,
      range: "I01–I08",
      title: "Hòa thanh & Phối khí",
      domain: "harmony",
      fallbackTotal: 100,
      fallbackFirst: "I01.01",
    },
    {
      id: "production",
      prefix: /^[P]/i,
      range: "P01–P07",
      title: "Mix & Master",
      domain: "mix",
      fallbackTotal: 90,
      fallbackFirst: "P01.01",
    },
  ];

  if (!units.length) {
    return buckets.map((b) => ({
      id: b.id,
      range: b.range,
      title: b.title,
      domain: b.domain,
      total: b.fallbackTotal,
      checked: 0,
      firstUnitId: b.fallbackFirst,
    }));
  }

  const assigned = new Set<string>();
  return buckets.map((b, idx) => {
    const matched = units.filter((u) => {
      if (assigned.has(u.id)) return false;
      if (b.prefix.test(u.id)) {
        assigned.add(u.id);
        return true;
      }
      if (idx === buckets.length - 1) {
        assigned.add(u.id);
        return true;
      }
      return false;
    });
    const checked = matched.filter((u) => checkedUnitIds.has(u.id)).length;
    return {
      id: b.id,
      range: b.range,
      title: b.title,
      domain: b.domain,
      total: matched.length,
      checked,
      firstUnitId: matched[0]?.id || b.fallbackFirst,
    };
  });
}
