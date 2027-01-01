import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowUpRight, ChevronDown } from "lucide-react";
import type { Lesson } from "./models";
import {
  buildPatchBayGraph,
  classifySkillDomain,
  DOMAIN_META,
  GENRE_FILTERS,
  lessonMatchesGenre,
  TIER_NAMES,
  type GenreFilterId,
} from "./learnDomain";

export function LearnTierGrid({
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
  const [tierFilter, setTierFilter] = useState<number | "all">("all");
  const [collapsedTiers, setCollapsedTiers] = useState<Record<number, boolean>>(
    {},
  );

  const graph = useMemo(
    () => buildPatchBayGraph(lessons, allLessons, selectedId, genre),
    [lessons, allLessons, selectedId, genre],
  );

  const tierGroups = useMemo(() => {
    return graph.columns
      .filter((col) => tierFilter === "all" || col.tierIndex === tierFilter)
      .map((col) => {
        const filtered = col.lessons.filter((l) =>
          lessonMatchesGenre(l, genre),
        );
        return {
          tierIndex: col.tierIndex,
          title: TIER_NAMES[col.tierIndex] || col.title,
          items: filtered,
          doneCount: filtered.filter((l) => l.steps >= 3).length,
        };
      })
      .filter((grp) => grp.items.length > 0);
  }, [graph.columns, tierFilter, genre]);

  function toggleCollapse(tierIdx: number) {
    setCollapsedTiers((prev) => ({
      ...prev,
      [tierIdx]: !prev[tierIdx],
    }));
  }

  let runningCardIndex = 0;

  return (
    <section
      className="learnStagePanel learnTierListPanel"
      aria-label="Danh sách kỹ năng theo tầng"
    >
      <div className="learnListFilterStack">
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
                className={
                  "learnFilterPill" + (genre === g.id ? " isActive" : "")
                }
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
          </div>
        </div>

        <div
          className="learnTierFilterRow"
          role="group"
          aria-label="Lọc nhanh theo tầng kỹ năng"
        >
          <button
            type="button"
            className={
              "learnTierPill" + (tierFilter === "all" ? " isActive" : "")
            }
            aria-pressed={tierFilter === "all"}
            onClick={() => setTierFilter("all")}
          >
            Tất cả tầng
          </button>
          {[0, 1, 2, 3, 4, 5].map((idx) => (
            <button
              key={idx}
              type="button"
              className={
                "learnTierPill" + (tierFilter === idx ? " isActive" : "")
              }
              aria-pressed={tierFilter === idx}
              onClick={() => setTierFilter(idx)}
            >
              Tầng {idx + 1}
            </button>
          ))}
        </div>
      </div>

      {/* Preserve exact `lessons` (`state.path`) `.row` order when filtered in list mode */}
      <div className="learnTierScrollArea" key={`${genre}-${tierFilter}`}>
        {!tierGroups.length ? (
          <div className="learnEmptyState">
            <p>Không có kỹ năng nào khớp với bộ lọc tầng / dòng nhạc hiện tại.</p>
          </div>
        ) : (
          tierGroups.map((group) => {
            const isCollapsed = Boolean(collapsedTiers[group.tierIndex]);
            return (
              <section
                key={group.tierIndex}
                className="learnTierSectionCard"
                aria-label={group.title}
              >
                <button
                  type="button"
                  className="learnTierSectionHead"
                  aria-expanded={!isCollapsed}
                  onClick={() => toggleCollapse(group.tierIndex)}
                >
                  <span className="tierHeadLeft">
                    <ChevronDown
                      className={
                        "tierHeadChevron" + (isCollapsed ? " isCollapsed" : "")
                      }
                      aria-hidden="true"
                    />
                    <strong>{group.title}</strong>
                  </span>
                  <span className="tierHeadStat studioMono">
                    {group.doneCount}/{group.items.length} đủ bước
                  </span>
                </button>

                {!isCollapsed && (
                  <div className="learnTierCardsGrid">
                    {group.items.map((lesson) => {
                      const staggerIdx = runningCardIndex++;
                      const delayMs = Math.min(staggerIdx * 15, 150);
                      const code = graph.codeMap.get(lesson.id) || "01";
                      const domain = classifySkillDomain(lesson);
                      const isSelected = lesson.id === selectedId;

                      return (
                        <div
                          key={lesson.id}
                          role="button"
                          tabIndex={0}
                          data-domain={domain}
                          aria-pressed={isSelected}
                          className={
                            "learnSkillCard gridCard" +
                            (isSelected ? " isSelected" : "") +
                            (lesson.due ? " isDue" : "") +
                            (lesson.steps >= 3 ? " isDone" : "")
                          }
                          style={{ animationDelay: `${delayMs}ms` }}
                          onClick={() => onSelect(lesson.id)}
                          onDoubleClick={() => onOpenLesson(lesson.id)}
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
                                {code}
                              </span>
                              <span className="skillDomainMicro">
                                {DOMAIN_META[domain].shortLabel}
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

                          <strong className="skillCardTitle">
                            {lesson.title}
                          </strong>

                          <div
                            className="skillCardProgressRow"
                            aria-hidden="true"
                          >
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
                )}
              </section>
            );
          })
        )}
      </div>
    </section>
  );
}
