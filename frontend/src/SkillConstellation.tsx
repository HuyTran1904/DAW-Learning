import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Sparkles, Compass, Clock, ShieldCheck, RotateCcw } from "lucide-react";
import type { Lesson } from "./models";

type GenreId = "all" | "vpop" | "ballad" | "rnb" | "trap";

const GENRE_ROUTES: {
  id: GenreId;
  label: string;
  hint: string;
  keywords: RegExp;
  recommendedGoal: string;
}[] = [
  {
    id: "all",
    label: "Toàn chòm sao",
    hint: "Nhìn tổng thể mạch tiên quyết giữa các miền kỹ năng từ nền tảng đến hoàn thiện.",
    keywords: /.*/,
    recommendedGoal: "",
  },
  {
    id: "vpop",
    label: "Pop / V-Pop",
    hint: "Tập trung cấu trúc Verse–Chorus, giọng hát rõ lời, cân bằng EQ/Nén và độ lớn bản xuất.",
    keywords: /signal|gain|eq|comp|vocal|hook|arrange|pop|chorus|mix|master|stereo|pan|reverb/i,
    recommendedGoal: "vocal_mix",
  },
  {
    id: "rnb",
    label: "R&B / Neo-Soul",
    hint: "Tập trung cảm giác groove thả sau phách, hợp âm mở rộng, xếp bè piano và không gian ấm.",
    keywords: /groove|triad|chord|harm|voic|piano|pocket|swing|rnb|vocal|delay|reverb|bass/i,
    recommendedGoal: "piano_triads",
  },
  {
    id: "trap",
    label: "Melodic Trap",
    hint: "Tập trung lập trình trống 1/16, hi-hat roll, chỉnh tông & kiểm soát đuôi 808 không đè kick.",
    keywords: /midi|beat|drum|groove|808|bass|sub|kick|sidechain|clip|limit|trap|low/i,
    recommendedGoal: "bass_808",
  },
  {
    id: "ballad",
    label: "Pop Ballad",
    hint: "Tập trung piano đệm, chuyển động động lực (dynamics), chiều sâu reverb và vocal giàu cảm xúc.",
    keywords: /piano|triad|chord|melod|dynamic|vocal|reverb|ballad|arrange|tempo/i,
    recommendedGoal: "piano_triads",
  },
];

export function SkillConstellation({
  lessons,
  activeGoal,
  resumeId,
}: {
  lessons: Lesson[];
  activeGoal: string;
  resumeId?: string;
}) {
  const [genre, setGenre] = useState<GenreId>("all");
  const [selectedId, setSelectedId] = useState<string>(
    () => resumeId || activeGoal || lessons[0]?.id || "",
  );

  const { columns, nodeMap, edges, highlightedIds, svgHeight, svgWidth } =
    useMemo(() => {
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

      const cols: Lesson[][] = Array.from({ length: 6 }, () => []);
      for (const l of lessons) {
        cols[getDepth(l.id)].push(l);
      }
      const nonEmptyCols = cols.filter((c) => c.length > 0);
      const maxRows = Math.max(1, ...nonEmptyCols.map((c) => c.length));
      const rowStep = 26;
      const colStep = 172;
      const padX = 76;
      const padY = 38;
      const width = Math.max(760, padX * 2 + Math.max(1, nonEmptyCols.length - 1) * colStep);
      const height = Math.max(250, padY * 2 + Math.max(0, maxRows - 1) * rowStep);

      const coords = new Map<
        string,
        { x: number; y: number; lesson: Lesson; col: number }
      >();

      nonEmptyCols.forEach((colLessons, colIdx) => {
        const display = colLessons;
        const count = display.length;
        const usableH = height - padY * 2;
        display.forEach((l, rowIdx) => {
          const x =
            nonEmptyCols.length === 1
              ? width / 2
              : padX + (colIdx * (width - padX * 2)) / (nonEmptyCols.length - 1);
          const y =
            count === 1
              ? height / 2
              : padY + (rowIdx * usableH) / (count - 1);
          coords.set(l.id, { x, y, lesson: l, col: colIdx });
        });
      });

      const activeGenre = GENRE_ROUTES.find((g) => g.id === genre)!;
      const focusSet = new Set<string>();

      function addWithAncestors(id: string) {
        if (focusSet.has(id) || !byId.has(id)) return;
        focusSet.add(id);
        for (const p of byId.get(id)!.prerequisites) addWithAncestors(p);
      }

      if (genre !== "all") {
        for (const l of lessons) {
          if (
            activeGenre.keywords.test(
              l.id + " " + l.title + " " + l.objective + " " + l.level,
            )
          ) {
            addWithAncestors(l.id);
          }
        }
      } else if (selectedId && byId.has(selectedId)) {
        addWithAncestors(selectedId);
        for (const l of lessons) {
          if (l.prerequisites.includes(selectedId)) focusSet.add(l.id);
        }
      }

      const links: { from: string; to: string; x1: number; y1: number; x2: number; y2: number; hot: boolean }[] = [];
      for (const l of lessons) {
        const target = coords.get(l.id);
        if (!target) continue;
        for (const p of l.prerequisites) {
          const source = coords.get(p);
          if (!source) continue;
          const hot = focusSet.has(l.id) && focusSet.has(p);
          links.push({
            from: p,
            to: l.id,
            x1: source.x,
            y1: source.y,
            x2: target.x,
            y2: target.y,
            hot,
          });
        }
      }

      return {
        columns: nonEmptyCols,
        nodeMap: coords,
        edges: links,
        highlightedIds: focusSet,
        svgHeight: height,
        svgWidth: width,
      };
    }, [lessons, genre, selectedId]);

  const inspected =
    nodeMap.get(selectedId)?.lesson || lessons[0];
  const currentGenre = GENRE_ROUTES.find((g) => g.id === genre)!;

  if (!lessons.length) return null;

  return (
    <div className="constellationWrap">
      <div className="constellationTop">
        <div>
          <b className="constellationEyebrow">
            <Compass aria-hidden="true" /> CHÒM SAO {lessons.length} KỸ NĂNG ·{" "}
            {columns.length} TẦNG TIÊN QUYẾT
          </b>
          <p className="constellationHint">{currentGenre.hint}</p>
        </div>
        <div
          className="genrePills"
          role="group"
          aria-label="Lọc ánh sáng theo dòng nhạc"
        >
          {GENRE_ROUTES.map((g) => (
            <button
              key={g.id}
              type="button"
              className={"genrePill" + (genre === g.id ? " active" : "")}
              aria-pressed={genre === g.id}
              onClick={() => setGenre(g.id)}
            >
              {g.label}
            </button>
          ))}
        </div>
      </div>

      <div className="constellationLegend" aria-hidden="true">
        <span>
          <i className="nodeDot idle" /> Chưa học
        </span>
        <span>
          <i className="nodeDot steps" /> Đủ 3 bước
        </span>
        <span>
          <i className="nodeDot confirmed" /> Có minh chứng
        </span>
        <span>
          <i className="nodeDot due" /> Đến hạn ôn
        </span>
      </div>

      <div className="constellationViewport">
        <svg
          className="constellationSvg"
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          role="img"
          aria-label="Sơ đồ kết nối các bài học kỹ năng sản xuất âm nhạc"
        >
          <defs>
            <linearGradient id="cableHot" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#5ce1ff" />
              <stop offset="55%" stopColor="#b892ff" />
              <stop offset="100%" stopColor="#5ef0c4" />
            </linearGradient>
          </defs>

          {columns.map((_, idx) => {
            const x =
              columns.length === 1
                ? svgWidth / 2
                : 76 + (idx * (svgWidth - 152)) / (columns.length - 1);
            return (
              <g key={idx} aria-hidden="true">
                <line
                  x1={x}
                  y1={16}
                  x2={x}
                  y2={svgHeight - 16}
                  stroke="rgba(116, 156, 218, 0.1)"
                  strokeDasharray="3 5"
                />
                <text
                  x={x}
                  y={18}
                  textAnchor="middle"
                  className="constellationTierLabel"
                >
                  Tầng {idx + 1}
                </text>
              </g>
            );
          })}

          {edges.map((e) => {
            const midX = (e.x1 + e.x2) / 2;
            const d = `M ${e.x1} ${e.y1} C ${midX} ${e.y1}, ${midX} ${e.y2}, ${e.x2} ${e.y2}`;
            return (
              <path
                key={e.from + "->" + e.to}
                d={d}
                fill="none"
                stroke={
                  e.hot ? "url(#cableHot)" : "rgba(114, 148, 204, 0.18)"
                }
                strokeWidth={e.hot ? 2.2 : 1.1}
                opacity={
                  genre !== "all" && !e.hot ? 0.25 : 1
                }
              />
            );
          })}

          {Array.from(nodeMap.values()).map(({ x, y, lesson }) => {
            const isSelected = inspected?.id === lesson.id;
            const isHot =
              highlightedIds.size === 0 || highlightedIds.has(lesson.id);
            const dimmed = genre !== "all" && !isHot;
            const fill = lesson.due
              ? "#ffb07c"
              : lesson.confirmed
                ? "#5ef0c4"
                : lesson.steps >= 3
                  ? "#5ce1ff"
                  : lesson.steps > 0
                    ? "#c29eff"
                    : "#344868";

            return (
              <g
                key={lesson.id}
                transform={`translate(${x}, ${y})`}
                className={
                  "constellationOrb" +
                  (isSelected ? " selected" : "") +
                  (dimmed ? " dimmed" : "")
                }
                onClick={() => setSelectedId(lesson.id)}
                style={{ cursor: "pointer" }}
              >
                {(isSelected || lesson.confirmed || lesson.due) && (
                  <circle
                    r={isSelected ? 14 : 11}
                    fill="none"
                    stroke={fill}
                    strokeWidth={isSelected ? 2 : 1.4}
                    opacity={isSelected ? 0.85 : 0.45}
                  />
                )}
                <circle
                  r={isSelected ? 7.5 : 5.8}
                  fill={fill}
                  stroke="#0b1220"
                  strokeWidth="1.6"
                />
                {isSelected && (
                  <text
                    y={-17}
                    textAnchor="middle"
                    className="constellationNodeText"
                  >
                    {lesson.title.slice(0, 26)}
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      {inspected && (
        <div className="constellationInspector">
          <div className="inspectorInfo">
            <div className="inspectorBadges">
              <span className="inspLevel">{inspected.level}</span>
              <span className="inspMeta">
                <Clock aria-hidden="true" /> {inspected.minutes} phút
              </span>
              {inspected.confirmed ? (
                <span className="inspState mint">
                  <ShieldCheck aria-hidden="true" /> Có minh chứng
                </span>
              ) : inspected.due ? (
                <span className="inspState peach">
                  <RotateCcw aria-hidden="true" /> Đến hạn ôn
                </span>
              ) : (
                <span className="inspState">
                  <Sparkles aria-hidden="true" /> {inspected.steps}/3 bước
                </span>
              )}
            </div>
            <strong>{inspected.title}</strong>
            <p>{inspected.objective}</p>
            {inspected.prerequisites.length > 0 && (
              <small>
                Tiên quyết:{" "}
                {inspected.prerequisites
                  .map((pid) => lessons.find((x) => x.id === pid)?.title || pid)
                  .join(" → ")}
              </small>
            )}
          </div>
          <Link className="constellationGo" to={"/learn/" + inspected.id}>
            Khám phá bài này →
          </Link>
        </div>
      )}
    </div>
  );
}
