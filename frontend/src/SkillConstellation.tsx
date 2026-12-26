import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import type { Lesson } from "./models";

type GenreId = "all" | "vpop" | "rnb" | "trap" | "ballad";

const GENRE_ROUTES: {
  id: GenreId;
  label: string;
  keywords: RegExp;
}[] = [
  { id: "all", label: "Tất cả", keywords: /.*/ },
  {
    id: "vpop",
    label: "Pop / V-Pop",
    keywords: /signal|gain|eq|comp|vocal|hook|arrange|pop|chorus|mix|master|stereo|pan|reverb/i,
  },
  {
    id: "rnb",
    label: "R&B / Neo-Soul",
    keywords: /groove|triad|chord|harm|voic|piano|pocket|swing|rnb|vocal|delay|reverb|bass/i,
  },
  {
    id: "trap",
    label: "Melodic Trap",
    keywords: /midi|beat|drum|groove|808|bass|sub|kick|sidechain|clip|limit|trap|low/i,
  },
  {
    id: "ballad",
    label: "Pop Ballad",
    keywords: /piano|triad|chord|melod|dynamic|vocal|reverb|ballad|arrange|tempo/i,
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
    () => activeGoal || resumeId || lessons[0]?.id || "",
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
      for (const l of lessons) cols[getDepth(l.id)].push(l);
      const nonEmptyCols = cols.filter((c) => c.length > 0);
      const maxRows = Math.max(1, ...nonEmptyCols.map((c) => c.length));

      const rowStep = 50;
      const colStep = 148;
      const padX = 76;
      const padY = 58;
      const width = Math.max(
        680,
        padX * 2 + Math.max(1, nonEmptyCols.length - 1) * colStep,
      );
      const height = Math.max(
        340,
        padY + 36 + Math.max(0, maxRows - 1) * rowStep,
      );

      const coords = new Map<
        string,
        { x: number; y: number; lesson: Lesson; col: number }
      >();

      nonEmptyCols.forEach((colLessons, colIdx) => {
        const count = colLessons.length;
        const usableH = height - padY - 38;
        colLessons.forEach((l, rowIdx) => {
          const x =
            nonEmptyCols.length === 1
              ? width / 2
              : padX + (colIdx * (width - padX * 2)) / (nonEmptyCols.length - 1);
          const y =
            count === 1
              ? padY + usableH / 2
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
      }

      const links: {
        from: string;
        to: string;
        x1: number;
        y1: number;
        x2: number;
        y2: number;
        hot: boolean;
      }[] = [];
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

  if (!lessons.length) return null;
  const inspectedEntry =
    nodeMap.get(selectedId) || Array.from(nodeMap.values())[0];
  const inspected = inspectedEntry?.lesson || lessons[0];
  const tierNum = (inspectedEntry?.col ?? 0) + 1;

  return (
    <div className="atelierConstellation">
      {/* Top Genre Filter Pills */}
      <div className="atelierGenreRow">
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

      {/* Split Master-Detail Grid (Matches Image 2) */}
      <div className="atelierMapSplit">
        <div className="atelierMapCanvasWrap">
          <div className="constellationLegend" aria-hidden="true">
            <span>
              <i className="ringIcon idle" /> Chưa học
            </span>
            <span>
              <i className="ringIcon practiced" /> Đã luyện 3/3
            </span>
            <span>
              <i className="ringIcon confirmed" /> Có minh chứng
            </span>
            {lessons.some((l) => l.due) && (
              <span>
                <i className="ringIcon due" /> Đến hạn ôn
              </span>
            )}
          </div>

          <div className="constellationViewport">
            <svg
              className="constellationSvg"
              viewBox={`0 0 ${svgWidth} ${svgHeight}`}
              role="img"
              aria-label="Sơ đồ kết nối các bài học kỹ năng sản xuất âm nhạc"
            >
              <defs>
                <linearGradient id="goldCable" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#c7a067" />
                  <stop offset="60%" stopColor="#e8cb9a" />
                  <stop offset="100%" stopColor="#f5e4c3" />
                </linearGradient>
                <radialGradient id="goldHalo">
                  <stop offset="0%" stopColor="#e8cb9a" stopOpacity="0.45" />
                  <stop offset="100%" stopColor="#d6b27c" stopOpacity="0" />
                </radialGradient>
              </defs>

              {/* Subtle Architectural Column Stripes & Tier Headers */}
              {columns.map((_, idx) => {
                const colW = svgWidth / columns.length;
                const cx =
                  columns.length === 1
                    ? svgWidth / 2
                    : 76 + (idx * (svgWidth - 152)) / (columns.length - 1);
                return (
                  <g key={idx} aria-hidden="true">
                    {idx % 2 === 1 && (
                      <rect
                        x={idx * colW}
                        y={0}
                        width={colW}
                        height={svgHeight}
                        fill="rgba(255, 255, 255, 0.014)"
                      />
                    )}
                    <text
                      x={cx}
                      y={22}
                      textAnchor="middle"
                      className="constellationTierLabel"
                    >
                      TẦNG {idx + 1}
                    </text>
                    <line
                      x1={cx}
                      y1={32}
                      x2={cx}
                      y2={svgHeight - 16}
                      stroke="rgba(255, 255, 255, 0.045)"
                    />
                  </g>
                );
              })}

              {/* Bezier Signal Cables */}
              {edges.map((e) => {
                const midX = (e.x1 + e.x2) / 2;
                const d = `M ${e.x1} ${e.y1} C ${midX} ${e.y1}, ${midX} ${e.y2}, ${e.x2} ${e.y2}`;
                return (
                  <path
                    key={e.from + "->" + e.to}
                    d={d}
                    fill="none"
                    stroke={
                      e.hot ? "url(#goldCable)" : "rgba(255, 255, 255, 0.11)"
                    }
                    strokeWidth={e.hot ? 1.9 : 1}
                    opacity={genre !== "all" && !e.hot ? 0.22 : 1}
                  />
                );
              })}

              {/* Skill Ring Nodes + Label Underneath */}
              {Array.from(nodeMap.values()).map(({ x, y, lesson }) => {
                const isSelected = inspected.id === lesson.id;
                const isHot =
                  highlightedIds.size === 0 || highlightedIds.has(lesson.id);
                const dimmed = genre !== "all" && !isHot;
                const ringStroke =
                  isSelected || lesson.confirmed || lesson.due
                    ? "#d6b27c"
                    : lesson.steps >= 3
                      ? "#e4e4e7"
                      : "#52525b";
                const shortLabel =
                  lesson.title.length > 21
                    ? lesson.title.slice(0, 20) + "…"
                    : lesson.title;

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
                    {isSelected && <circle r="22" fill="url(#goldHalo)" />}
                    <circle
                      r={isSelected ? 11 : 9}
                      fill="#0d0d10"
                      stroke={ringStroke}
                      strokeWidth={isSelected ? 2 : 1.5}
                    />
                    {(isSelected || lesson.confirmed) && (
                      <circle
                        r={isSelected ? 5 : 4}
                        fill="#e6c796"
                      />
                    )}
                    {!isSelected && !lesson.confirmed && lesson.steps > 0 && (
                      <circle
                        r="3.2"
                        fill={lesson.due ? "#d6b27c" : "#d4d4dc"}
                      />
                    )}
                    <text
                      y={isSelected ? 24 : 21}
                      textAnchor="middle"
                      className={
                        "constellationCaption" +
                        (isSelected ? " activeCaption" : "")
                      }
                    >
                      {shortLabel}
                    </text>
                  </g>
                );
              })}
            </svg>
          </div>
        </div>

        {/* Right Sticky Inspector Card (Matches Image 2 Drawer) */}
        <aside className="atelierInspectorCard" aria-label="Chi tiết kỹ năng đang chọn">
          <span className="inspectorTierBadge">
            ● TẦNG {tierNum} · {inspected.level.toUpperCase()}
          </span>
          <h3>{inspected.title}</h3>
          <small className="inspectorSubMeta">
            {inspected.minutes} phút · {inspected.level}
          </small>

          <div className="inspectorSection">
            <span className="inspectorLabel">TIÊN QUYẾT</span>
            {inspected.prerequisites.length > 0 ? (
              <div className="prereqChips">
                {inspected.prerequisites.map((pid) => {
                  const pre = lessons.find((x) => x.id === pid);
                  return (
                    <button
                      key={pid}
                      type="button"
                      className="prereqChip"
                      onClick={() => setSelectedId(pid)}
                    >
                      {pre?.title || pid}
                    </button>
                  );
                })}
              </div>
            ) : (
              <small className="prereqNone">
                Kỹ năng nền tảng · Không yêu cầu bài trước
              </small>
            )}
          </div>

          <div className="inspectorSection">
            <span className="inspectorLabel">MỤC TIÊU</span>
            <p>{inspected.objective}</p>
          </div>

          <div className="inspectorFootStats">
            <span>
              Tiến độ: <b>{inspected.steps}/3 bước</b>
            </span>
            <span className="goldText">
              {inspected.confirmed
                ? "Có minh chứng"
                : inspected.due
                  ? "Đến hạn ôn"
                  : "Thực hành DAW"}
            </span>
          </div>

          <Link className="atelierInspectorCta" to={"/learn/" + inspected.id}>
            Mở bài học →
          </Link>
        </aside>
      </div>
    </div>
  );
}
