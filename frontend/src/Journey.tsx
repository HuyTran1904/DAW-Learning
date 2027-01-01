import { useEffect, useMemo, useRef, useState } from "react";
import {
  Link,
  Navigate,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import { ArrowLeft, ChevronLeft, ChevronRight } from "lucide-react";
import type { Library } from "./score";
import { request } from "./http";
import { LessonBody } from "./LessonBody";
import { LearnControlBar } from "./LearnControlBar";
import { LearnPatchBay } from "./LearnPatchBay";
import { LearnTierGrid } from "./LearnTierGrid";
import { LearnInspectorDock } from "./LearnInspectorDock";
import {
  buildPatchBayGraph,
  type GenreFilterId,
  type LearnViewMode,
} from "./learnDomain";
import "./styles/learn-studio.css";
import "./styles/lesson-calm.css";

type Props = { data: Library; refresh: () => void };

export function plain(s: string) {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replaceAll("đ", "d")
    .trim();
}

export function Journal({
  data,
  refresh,
  skill = "",
}: Props & { skill?: string }) {
  const [status, set] = useState("");
  async function add() {
    set("Đang ghi…");
    try {
      const { total } = await request<{ total: number }>("minutes", "POST", {
        expected: data.today,
        skill,
        minutes: 15,
      });
      set("Hôm nay đã ghi " + total + " phút");
      refresh();
    } catch {
      set("Chưa xác nhận. Kiểm tra lại tổng phút trước khi thử lại.");
      refresh();
    }
  }
  return (
    <div className="journal">
      <div className="tools">
        <button disabled={status === "Đang ghi…"} onClick={add}>
          Ghi thêm 15 phút{skill ? " cho bài này" : ""}
        </button>
        <small>{data.minutes} phút tuần này</small>
      </div>
      <span role="status">{status}</span>
    </div>
  );
}

export function Journey({ data, refresh }: Props) {
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const [status, set] = useState("");
  const [viewMode, setViewMode] = useState<LearnViewMode>("map");
  const [genre, setGenre] = useState<GenreFilterId>("all");
  const [dueOnly, setDueOnly] = useState(false);
  const [selectedId, setSelectedId] = useState<string>(
    () =>
      data.goal ||
      data.resume ||
      data.lessons.find((l) => l.steps < 3)?.id ||
      data.lessons[0]?.id ||
      "",
  );
  const searchInputRef = useRef<HTMLInputElement>(null);

  const q = params.get("q") || "";
  const full = params.has("all") || !data.path.length || !!q;

  const baseLessons = useMemo(
    () =>
      full
        ? data.lessons
        : data.path.flatMap((id) => data.lessons.filter((l) => l.id === id)),
    [full, data.lessons, data.path],
  );

  const dueLessons = useMemo(
    () => data.lessons.filter((l) => l.due),
    [data.lessons],
  );

  const visible = useMemo(() => {
    const textFiltered = q
      ? baseLessons.filter((l) =>
          plain(l.title + " " + l.objective + " " + l.id).includes(plain(q)),
        )
      : baseLessons;
    return dueOnly ? textFiltered.filter((l) => l.due) : textFiltered;
  }, [baseLessons, q, dueOnly]);

  const resumeLesson = useMemo(() => {
    if (data.resume) {
      const exact = data.lessons.find((l) => l.id === data.resume);
      if (exact) return exact;
    }
    return (
      baseLessons.find((l) => l.steps < 3) ||
      data.lessons.find((l) => l.steps < 3) ||
      data.lessons[0]
    );
  }, [data.resume, data.lessons, baseLessons]);

  const effectiveSelectedId = useMemo(() => {
    if (visible.some((l) => l.id === selectedId)) return selectedId;
    if (visible.length > 0) return visible[0].id;
    return selectedId || data.lessons[0]?.id || "";
  }, [visible, selectedId, data.lessons]);

  const navGraph = useMemo(
    () =>
      buildPatchBayGraph(visible, data.lessons, effectiveSelectedId, genre),
    [visible, data.lessons, effectiveSelectedId, genre],
  );

  const inspectedLesson =
    data.lessons.find((l) => l.id === effectiveSelectedId) || visible[0];
  const inspectedPlacement = navGraph.placements.get(effectiveSelectedId);
  const inspectedCode =
    navGraph.codeMap.get(effectiveSelectedId) ||
    String(
      Math.max(
        0,
        data.lessons.findIndex((l) => l.id === effectiveSelectedId),
      ) + 1,
    ).padStart(2, "0");
  const inspectedTier = inspectedPlacement?.tierIndex ?? 0;

  async function changeGoal(goal: string) {
    set("Đang lưu…");
    try {
      await request("goal/" + goal, "PUT");
      setSelectedId(goal);
      refresh();
      setParams({});
      set("Đã lưu mục tiêu");
    } catch {
      set("Không lưu được mục tiêu. Hãy chọn lại.");
    }
  }

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      const tag = target?.tagName || "";
      const inField =
        tag === "INPUT" ||
        tag === "TEXTAREA" ||
        tag === "SELECT" ||
        Boolean(target?.isContentEditable);

      if (inField) {
        if (e.key === "Escape" && target === searchInputRef.current) {
          searchInputRef.current?.blur();
        }
        return;
      }

      if (e.key === "1") {
        e.preventDefault();
        setViewMode("map");
        return;
      }
      if (e.key === "2") {
        e.preventDefault();
        setViewMode("list");
        return;
      }
      if (e.key === "/") {
        e.preventDefault();
        searchInputRef.current?.focus();
        searchInputRef.current?.select();
        return;
      }
      if (
        e.key === "Enter" &&
        effectiveSelectedId &&
        tag !== "BUTTON" &&
        tag !== "A"
      ) {
        e.preventDefault();
        navigate("/learn/" + effectiveSelectedId);
        return;
      }

      if (
        e.key === "ArrowUp" ||
        e.key === "ArrowDown" ||
        e.key === "ArrowLeft" ||
        e.key === "ArrowRight"
      ) {
        if (!visible.length) return;
        e.preventDefault();

        if (viewMode === "map" && navGraph.columns.length > 0) {
          let cIdx = navGraph.columns.findIndex((c) =>
            c.lessons.some((l) => l.id === effectiveSelectedId),
          );
          if (cIdx < 0) cIdx = 0;
          const col = navGraph.columns[cIdx];
          let rIdx = col.lessons.findIndex(
            (l) => l.id === effectiveSelectedId,
          );
          if (rIdx < 0) rIdx = 0;

          if (e.key === "ArrowUp") {
            const nextRow = Math.max(0, rIdx - 1);
            setSelectedId(col.lessons[nextRow].id);
          } else if (e.key === "ArrowDown") {
            const nextRow = Math.min(col.lessons.length - 1, rIdx + 1);
            setSelectedId(col.lessons[nextRow].id);
          } else if (e.key === "ArrowLeft" && cIdx > 0) {
            const prevCol = navGraph.columns[cIdx - 1];
            const nextRow = Math.min(prevCol.lessons.length - 1, rIdx);
            setSelectedId(prevCol.lessons[nextRow].id);
          } else if (
            e.key === "ArrowRight" &&
            cIdx < navGraph.columns.length - 1
          ) {
            const nextCol = navGraph.columns[cIdx + 1];
            const nextRow = Math.min(nextCol.lessons.length - 1, rIdx);
            setSelectedId(nextCol.lessons[nextRow].id);
          }
          return;
        }

        // Mode B (3-column Tier Grid)
        const flatList = navGraph.columns.flatMap((c) => c.lessons);
        if (!flatList.length) return;
        const idx = Math.max(
          0,
          flatList.findIndex((l) => l.id === effectiveSelectedId),
        );
        const delta =
          e.key === "ArrowLeft"
            ? -1
            : e.key === "ArrowRight"
              ? 1
              : e.key === "ArrowUp"
                ? -3
                : 3;
        const nextIdx = Math.max(0, Math.min(flatList.length - 1, idx + delta));
        setSelectedId(flatList[nextIdx].id);
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [effectiveSelectedId, navGraph.columns, navigate, viewMode, visible]);

  return (
    <div className="learnStudioWorkspace">
      <LearnControlBar
        data={data}
        resumeLesson={resumeLesson}
        dueCount={dueLessons.length}
        dueOnly={dueOnly}
        onToggleDueOnly={() => setDueOnly((prev) => !prev)}
        onOpenLesson={(id) => navigate("/learn/" + id)}
        query={q}
        onQueryChange={(nextQ) =>
          setParams(nextQ ? { q: nextQ } : {}, { replace: true })
        }
        searchInputRef={searchInputRef}
        viewMode={viewMode}
        onViewModeChange={setViewMode}
      />

      <div className="learnSplitWorkspace">
        {viewMode === "map" ? (
          <LearnPatchBay
            lessons={visible}
            allLessons={data.lessons}
            selectedId={effectiveSelectedId}
            onSelect={setSelectedId}
            onOpenLesson={(id) => navigate("/learn/" + id)}
            genre={genre}
            onGenreChange={setGenre}
            activeGoal={data.goal}
            goalSaving={status === "Đang lưu…"}
            onGoalChange={(goal) => void changeGoal(goal)}
            isFull={full}
            onToggleFull={() => setParams(full ? {} : { all: "1" })}
            goalStatus={status}
          />
        ) : (
          <LearnTierGrid
            lessons={visible}
            allLessons={data.lessons}
            selectedId={effectiveSelectedId}
            onSelect={setSelectedId}
            onOpenLesson={(id) => navigate("/learn/" + id)}
            genre={genre}
            onGenreChange={setGenre}
            activeGoal={data.goal}
            goalSaving={status === "Đang lưu…"}
            onGoalChange={(goal) => void changeGoal(goal)}
            isFull={full}
            onToggleFull={() => setParams(full ? {} : { all: "1" })}
            goalStatus={status}
          />
        )}

        <LearnInspectorDock
          lesson={inspectedLesson}
          allLessons={data.lessons}
          tierIndex={inspectedTier}
          code={inspectedCode}
          dueLessons={dueLessons}
          codeMap={navGraph.codeMap}
          onSelectSkill={(id) => {
            if (dueOnly && !dueLessons.some((d) => d.id === id)) {
              setDueOnly(false);
            }
            setSelectedId(id);
          }}
          onOpenLesson={(id) => navigate("/learn/" + id)}
          onSelectGenre={setGenre}
        />
      </div>
    </div>
  );
}

export function Preview({ data, refresh }: Props) {
  const { id } = useParams();
  const idx = data.lessons.findIndex((x) => x.id === id);
  const l = idx >= 0 ? data.lessons[idx] : undefined;
  if (!l) return <Navigate to="/learn" replace />;

  const prevLesson = idx > 0 ? data.lessons[idx - 1] : undefined;
  const nextLesson =
    idx >= 0 && idx < data.lessons.length - 1
      ? data.lessons[idx + 1]
      : undefined;
  const code = String(idx + 1).padStart(2, "0");
  const prereqs = l.prerequisites
    .map((pid) => data.lessons.find((x) => x.id === pid))
    .filter((x): x is NonNullable<typeof x> => Boolean(x));

  const quickAction =
    l.id === "groove" ? (
      <Link className="cta calmDrillCta" to="/studio?task=split">
        Luyện nhịp với hi-hat
      </Link>
    ) : l.id === "midi_edit" ? (
      <Link className="cta calmDrillCta" to="/practice/clap">
        Căn nhịp tiếng vỗ tay
      </Link>
    ) : l.id === "piano_triads" ? (
      <Link className="cta calmDrillCta" to="/practice/triad">
        Dựng hợp âm Đô trưởng
      </Link>
    ) : l.id === "bass_808" ? (
      <Link className="cta calmDrillCta" to="/practice/bass">
        Rút ngắn nốt bass
      </Link>
    ) : null;

  return (
    <div className="calmLessonWorkspace">
      <header className="calmLessonHeader">
        <div className="calmLessonHeadLeft">
          <Link className="calmBackLink" to="/learn">
            <ArrowLeft aria-hidden="true" />
            <span>Mục lục</span>
          </Link>
          <span className="calmLessonCode studioMono">#{code}</span>
          <h1 className="calmLessonTitle">{l.title}</h1>
        </div>

        <div className="calmLessonHeadRight">
          <span className="calmLessonStepPill studioMono">
            {l.steps}/3 bước
          </span>
          <div className="calmLessonNavGroup">
            {prevLesson ? (
              <Link
                className="calmNavBtn"
                to={"/learn/" + prevLesson.id}
                title={`Bài trước: ${prevLesson.title}`}
              >
                <ChevronLeft aria-hidden="true" />
                <span>Bài trước</span>
              </Link>
            ) : (
              <span className="calmNavBtn isDisabled" aria-disabled="true">
                <ChevronLeft aria-hidden="true" />
                <span>Bài trước</span>
              </span>
            )}
            {nextLesson ? (
              <Link
                className="calmNavBtn"
                to={"/learn/" + nextLesson.id}
                title={`Bài sau: ${nextLesson.title}`}
              >
                <span>Bài sau</span>
                <ChevronRight aria-hidden="true" />
              </Link>
            ) : (
              <span className="calmNavBtn isDisabled" aria-disabled="true">
                <span>Bài sau</span>
                <ChevronRight aria-hidden="true" />
              </span>
            )}
          </div>
        </div>
      </header>

      <LessonBody
        key={l.id}
        id={l.id}
        refresh={refresh}
        lessonMeta={l}
        nextLesson={nextLesson}
        prereqs={prereqs}
        quickAction={quickAction}
        journalSlot={
          <Journal
            key={"minutes-" + l.id}
            data={data}
            refresh={refresh}
            skill={l.id}
          />
        }
      />
    </div>
  );
}
