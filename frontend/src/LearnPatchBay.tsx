import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, Crosshair } from "lucide-react";
import type { Lesson } from "./models";
import {
  buildPatchBayGraph,
  DOMAIN_META,
  GENRE_FILTERS,
  PATCH_CARD_H,
  PATCH_CARD_W,
  type GenreFilterId,
} from "./learnDomain";

export function LearnPatchBay({
  lessons,
  allLessons,
  selectedId,
  onSelect,
  onOpenLesson,
  genre,
  onGenreChange,
  activeGoal,
  goalSaving,
  onGoalChange,
  isFull,
  onToggleFull,
  goalStatus,
}: {
  lessons: Lesson[];
  allLessons: Lesson[];
  selectedId: string;
  onSelect: (id: string) => void;
  onOpenLesson: (id: string) => void;
  genre: GenreFilterId;
  onGenreChange: (g: GenreFilterId) => void;
  activeGoal: string;
  goalSaving: boolean;
  onGoalChange: (goal: string) => void;
  isFull: boolean;
  onToggleFull: () => void;
  goalStatus: string;
}) {
  const [hoveredId, setHoveredId] = useState<string>("");
  const viewportRef = useRef<HTMLDivElement>(null);
  const focusId = hoveredId || selectedId;

  const graph = useMemo(
    () => buildPatchBayGraph(lessons, allLessons, focusId, genre),
    [lessons, allLessons, focusId, genre],
  );

  function centerOnSkill(targetId: string, smooth = true) {
    const viewport = viewportRef.current;
    const node = graph.placements.get(targetId);
    if (!viewport || !node) return;
    const left = Math.max(
      0,
      node.x + PATCH_CARD_W / 2 - viewport.clientWidth / 2,
    );
    const top = Math.max(
      0,
      node.y + PATCH_CARD_H / 2 - viewport.clientHeight / 2,
    );
    if (typeof viewport.scrollTo === "function") {
      viewport.scrollTo({
        left,
        top,
        behavior: smooth ? "smooth" : "auto",
      });
    } else {
      viewport.scrollLeft = left;
      viewport.scrollTop = top;
    }
  }

  useEffect(() => {
    const viewport = viewportRef.current;
    const node = graph.placements.get(selectedId);
    if (!viewport || !node) return;
    const margin = 36;
    const outLeft = node.x < viewport.scrollLeft + margin;
    const outRight =
      node.x + PATCH_CARD_W >
      viewport.scrollLeft + viewport.clientWidth - margin;
    const outTop = node.y < viewport.scrollTop + margin;
    const outBottom =
      node.y + PATCH_CARD_H >
      viewport.scrollTop + viewport.clientHeight - margin;
    if (outLeft || outRight || outTop || outBottom) {
      centerOnSkill(selectedId, true);
    }
  }, [selectedId, graph.placements]);

  return (
    <section
      className="learnStagePanel learnPatchBayPanel"
      aria-label="Bản đồ 65 kỹ năng"
    >
      <div className="learnFilterStrip">
        <div
          className="learnGenrePills"
          role="group"
          aria-label="Lọc theo dòng nhạc"
        >
          {GENRE_FILTERS.map((g) => (
            <button
              key={g.id}
              type="button"
              className={"learnFilterPill" + (genre === g.id ? " isActive" : "")}
              aria-pressed={genre === g.id}
              onClick={() => onGenreChange(g.id)}
            >
              {g.label}
            </button>
          ))}
        </div>

        <div className="learnFilterRight">
          <label className="learnGoalPill">
            <span className="learnGoalLabel">Mục tiêu học</span>
            <select
              aria-label="Mục tiêu học"
              value={activeGoal}
              disabled={goalSaving}
              onChange={(e) => onGoalChange(e.target.value)}
            >
              <option value="" disabled>
                Tất cả 65 kỹ năng
              </option>
              {allLessons.map((l) => (
                <option value={l.id} key={l.id}>
                  {l.title}
                </option>
              ))}
            </select>
          </label>
          {activeGoal && (
            <button
              type="button"
              className="learnFilterPill learnGoalScopeBtn"
              onClick={onToggleFull}
            >
              {isFull ? "Về mục tiêu" : "Toàn bộ bài"}
            </button>
          )}
          {goalStatus && (
            <span className="srOnly" role="status">
              {goalStatus}
            </span>
          )}

          <div className="learnLegend" aria-hidden="true">
            <span>
              <i className="legendDot idle" /> Chưa học
            </span>
            <span>
              <i className="legendDot done" /> Đủ 3/3
            </span>
            <span>
              <i className="legendDot due" /> Đến hạn ôn
            </span>
          </div>

          <button
            type="button"
            className="learnCenterBtn"
            onClick={() => centerOnSkill(selectedId, true)}
            title="Căn giữa kỹ năng đang chọn"
          >
            <Crosshair aria-hidden="true" />
            <span>Căn giữa</span>
          </button>
        </div>
      </div>

      {!lessons.length ? (
        <div className="learnEmptyState">
          <p>Không tìm thấy bài phù hợp. Thử từ khóa ngắn hơn hoặc tắt bộ lọc.</p>
        </div>
      ) : (
        <div className="learnPatchViewport" ref={viewportRef}>
          <div
            className="learnPatchStickyHeaders"
            style={{ width: graph.boardWidth + "px" }}
          >
            {graph.columns.map((col) => (
              <div
                key={col.tierIndex}
                className="learnTierColHeader"
                style={{
                  left: col.x + "px",
                  width: PATCH_CARD_W + "px",
                }}
              >
                <span className="tierColName">{col.title}</span>
                <span className="tierColCount studioMono">
                  {col.doneCount}/{col.lessons.length}
                </span>
              </div>
            ))}
          </div>

          <div
            className="learnPatchBoard"
            style={{
              width: graph.boardWidth + "px",
              height: graph.boardHeight - 32 + "px",
            }}
          >
            {/* DAW Patch Bay Bezier Signal Cables */}
            <svg
              className="learnPatchSvg"
              width={graph.boardWidth}
              height={graph.boardHeight - 32}
              viewBox={`0 32 ${graph.boardWidth} ${graph.boardHeight - 32}`}
              aria-hidden="true"
            >
              {graph.edges.map((edge) => {
                const dx = Math.max(26, (edge.x2 - edge.x1) * 0.52);
                const d = `M ${edge.x1} ${edge.y1} C ${edge.x1 + dx} ${edge.y1}, ${edge.x2 - dx} ${edge.y2}, ${edge.x2} ${edge.y2}`;
                const isHot = edge.flow !== "idle";
                return (
                  <g key={edge.key} className={`patchCableGroup ${edge.flow}`}>
                    <path className="patchCableBase" d={d} />
                    {isHot && <path className="patchCablePulse" d={d} />}
                  </g>
                );
              })}
            </svg>

            {/* Skill Module Cards — Rendered in exact `lessons` (`state.path`) DOM order! */}
            {lessons.map((lesson) => {
              const node = graph.placements.get(lesson.id);
              if (!node) return null;
              const isSelected = lesson.id === selectedId;
              const isRelated =
                graph.relatedIds.size === 0 || graph.relatedIds.has(lesson.id);
              const matchesGenre =
                genre === "all" || graph.genreMatchedIds.has(lesson.id);
              const isDimmed = !isSelected && (!isRelated || !matchesGenre);

              return (
                <div
                  key={lesson.id}
                  role="button"
                  tabIndex={0}
                  data-domain={node.domain}
                  aria-pressed={isSelected}
                  className={
                    "learnSkillCard patchCard" +
                    (isSelected ? " isSelected" : "") +
                    (isDimmed ? " isDimmed" : "") +
                    (lesson.due ? " isDue" : "") +
                    (lesson.steps >= 3 ? " isDone" : "")
                  }
                  style={{
                    left: node.x + "px",
                    top: node.y - 32 + "px",
                    width: PATCH_CARD_W + "px",
                    height: PATCH_CARD_H + "px",
                  }}
                  onClick={() => onSelect(lesson.id)}
                  onDoubleClick={() => onOpenLesson(lesson.id)}
                  onMouseEnter={() => setHoveredId(lesson.id)}
                  onMouseLeave={() =>
                    setHoveredId((prev) => (prev === lesson.id ? "" : prev))
                  }
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      e.stopPropagation();
                      onOpenLesson(lesson.id);
                    } else if (e.key === " ") {
                      e.preventDefault();
                      onSelect(lesson.id);
                    }
                  }}
                >
                  <div className="skillCardTop">
                    <span className="skillCodeGroup">
                      <span className="skillCodeBadge studioMono">
                        {node.code}
                      </span>
                      <span className="skillDomainMicro">
                        {DOMAIN_META[node.domain].shortLabel}
                      </span>
                    </span>
                    <div className="skillCardMetaRight">
                      {lesson.due ? (
                        <i
                          className="skillStatusDot due"
                          title="Đến hạn ôn"
                        />
                      ) : lesson.confirmed || lesson.steps >= 3 ? (
                        <i
                          className="skillStatusDot done"
                          title="Đã đủ 3/3 bước"
                        />
                      ) : null}
                      <span className="skillDuration studioMono">
                        {lesson.minutes}p
                      </span>
                      <Link
                        to={"/learn/" + lesson.id}
                        className="row skillQuickOpenLink"
                        aria-label={`Mở bài ${lesson.title}`}
                        title={`Mở bài: ${lesson.title}`}
                        onClick={(e) => e.stopPropagation()}
                      >
                        <ArrowUpRight aria-hidden="true" />
                      </Link>
                    </div>
                  </div>

                  <strong className="skillCardTitle">{lesson.title}</strong>

                  <div className="skillCardProgressRow" aria-hidden="true">
                    <div className="skillMiniSteps">
                      {[0, 1, 2].map((stepIdx) => (
                        <span
                          key={stepIdx}
                          className={
                            "skillMiniStep" +
                            (lesson.steps > stepIdx ? " filled" : "")
                          }
                        />
                      ))}
                    </div>
                    <span className="skillStepCount studioMono">
                      {lesson.steps}/3
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </section>
  );
}
