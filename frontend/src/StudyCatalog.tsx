import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { Check, Music, Play, Search, X } from "lucide-react";
import { studyMinutes } from "./studyDecision";
import { reviewDates, searchText, symptoms } from "./studyReview";
import { phases, root, scales } from "./studyLabels";
import { gear } from "./styleBriefs";
import type { Notebook, Practice, RecordEntry, UnitCard } from "./models";
import { WaveFormat } from "./StudyMedia";
import { SelfStudyFilterPopover } from "./SelfStudyFilterPopover";
import {
  SelfStudyDiagnosticModal,
  SelfStudyNotebookModal,
  SelfStudyPreviewDrawer,
  useCalmAudioPreview,
} from "./SelfStudyPreviewDrawer";

const QUICK_CHECK_KEY = "daw-self-quick-checks-v1";

const diagnoses = [
  [
    "Từ dự án trống, phát và mở lại một WAV của bạn. Vướng ở đường tiếng hay bản xuất?",
    "Z01.08",
    "Z02.09",
  ],
  [
    "Làm vòng mới, gõ qua hai vòng rồi nghe mono. Vướng ở nhịp hay cân bằng?",
    "F01.01",
    "F05.05",
  ],
  [
    "Biến một loop thành demo có kết. Cú trống bị chìm hay đoạn sau chưa khác?",
    "P02.06",
    "P06.04",
  ],
  [
    "Nghe lại bản hoàn chỉnh sau khi nghỉ. Lời bị che hay đuôi bài bị cắt?",
    "I05.07",
    "I08.06",
  ],
  [
    "Đổi màu đệm cho một lead rồi kiểm ở loa khác. Vướng ở hòa âm hay khả năng chuyển hệ?",
    "A01.10",
    "A07.06",
  ],
  [
    "Tự thử giao lại một EP khi đổi yêu cầu. Khó diễn giải phản hồi hay đóng gói?",
    "R03.01",
    "R04.10",
  ],
] as const;

type ChapterGroup = {
  code: string;
  index: number;
  level: number;
  title: string;
  units: UnitCard[];
};

function readQuickChecks(): string[] {
  try {
    const raw = JSON.parse(localStorage.getItem(QUICK_CHECK_KEY) || "[]");
    return Array.isArray(raw) ? raw.filter((x) => typeof x === "string") : [];
  } catch {
    return [];
  }
}

export function Index({
  units,
  rows,
  resume,
  book,
  formNode,
  onCloseBook,
}: {
  units: UnitCard[];
  rows: RecordEntry[];
  resume?: { resumeStudy: boolean; book?: Notebook; fromWork?: string };
  book?: Notebook;
  formNode?: React.ReactNode;
  onCloseBook?: () => void;
}) {
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const q = params.get("search") ?? "";
  const time = Number(params.get("minutes")) || 0;
  const kit = params.get("gear") ?? "";
  const style = params.get("genre") ?? "";
  const dueOnly = params.get("due") === "1";

  const [levelFilter, setLevelFilter] = useState<number | "all">("all");
  const [selectedModule, setSelectedModule] = useState<string>("");
  const [section, scope] = useState("");
  const [links, suggest] = useState<Practice[]>([]);
  const [popoverOpen, setPopoverOpen] = useState(
    () => params.get("start") === "demo",
  );
  const [previewUnit, setPreviewUnit] = useState<UnitCard | null>(null);
  const [notebookOpen, setNotebookOpen] = useState(false);
  const [diagOpen, setDiagOpen] = useState(false);
  const [showWelcome, setShowWelcome] = useState(true);
  const [quickChecks, setQuickChecks] = useState<string[]>(readQuickChecks);

  const searchInputRef = useRef<HTMLInputElement>(null);
  const audioPreview = useCalmAudioPreview();

  const update = (field: string, v: string) => {
    const next = new URLSearchParams(params);
    if (v) next.set(field, v);
    else next.delete(field);
    setParams(next, { replace: true, state: resume });
  };

  // Build ordered 35-chapter list
  const allChapters = useMemo<ChapterGroup[]>(() => {
    const map = new Map<string, ChapterGroup>();
    let idx = 0;
    for (const u of units) {
      let group = map.get(u.module);
      if (!group) {
        idx += 1;
        group = {
          code: u.id.slice(0, 3),
          index: idx,
          level: u.level,
          title: u.module,
          units: [],
        };
        map.set(u.module, group);
      }
      group.units.push(u);
    }
    return [...map.values()];
  }, [units]);

  // Saved server self-checks & due dates
  const serverCheckedSet = useMemo(() => {
    const s = new Set<string>();
    for (const r of rows) {
      if (r.entry.state === "checked") s.add(r.entry.unit);
    }
    return s;
  }, [rows]);

  const dueUnitSet = useMemo(() => {
    const now = Date.now();
    const s = new Set<string>();
    const byUnit = new Map<string, RecordEntry[]>();
    for (const r of rows) {
      const list = byUnit.get(r.entry.unit) || [];
      list.push(r);
      byUnit.set(r.entry.unit, list);
    }
    for (const [uid, list] of byUnit) {
      const dates = reviewDates(list);
      if (dates.some((d) => !d.done && d.at <= now)) {
        s.add(uid);
      }
    }
    return s;
  }, [rows]);

  const checkedSet = useMemo(() => {
    const s = new Set<string>(serverCheckedSet);
    for (const id of quickChecks) s.add(id);
    return s;
  }, [serverCheckedSet, quickChecks]);

  function toggleQuickCheck(unitId: string) {
    setQuickChecks((prev) => {
      const exists = prev.includes(unitId);
      const next = exists
        ? prev.filter((x) => x !== unitId)
        : [...prev, unitId];
      try {
        localStorage.setItem(QUICK_CHECK_KEY, JSON.stringify(next));
      } catch {
        /* optional */
      }
      return next;
    });
  }

  // Restore focus & active chapter from sessionStorage ("catalog11")
  useLayoutEffect(() => {
    try {
      const item = sessionStorage.getItem("catalog11");
      if (item) {
        sessionStorage.removeItem("catalog11");
        const found = units.find((u) => u.id === item);
        if (found) setSelectedModule(found.module);
        requestAnimationFrame(() => {
          const el = document.getElementById("unit-" + item);
          if (el) {
            el.focus();
            el.scrollIntoView({ block: "center" });
          }
        });
      }
    } catch {
      /* storage is optional */
    }
  }, [units]);

  // Offline contextual practice search (/api/v1/self/practice)
  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      if (q.trim().length < 4) return;
      try {
        const res = await fetch("/api/v1/self/practice", {
          method: "POST",
          signal: controller.signal,
          headers: { "content-type": "application/json", "x-classroom": "1" },
          body: JSON.stringify({ question: q, module: section }),
        });
        if (!res.ok) return;
        const found: Practice[] = await res.json();
        if (!controller.signal.aborted) suggest(found);
      } catch {
        /* The text filter stays available offline. */
      }
    }, 320);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [q, section]);

  const recent = rows.at(-1);

  // Filtered units across catalog
  const filtered = useMemo(
    () =>
      units.filter(
        (t) =>
          (!kit || (kit === "basic" ? !gear(t.id) : gear(t.id).includes(kit))) &&
          (!style || ["P01.01", "A08.02", "A08.10"].includes(t.id)) &&
          (!time || studyMinutes(t) <= time) &&
          (!dueOnly || dueUnitSet.has(t.id)) &&
          searchText(
            [
              t.id,
              t.goal,
              t.module,
              t.listen,
              symptoms[t.id],
              ...t.legacy,
            ].join(" "),
          ).includes(searchText(q)),
      ),
    [units, kit, style, time, dueOnly, dueUnitSet, q],
  );

  const visibleChapters = useMemo(() => {
    return allChapters.filter((ch) =>
      levelFilter === "all" ? true : ch.level === levelFilter,
    );
  }, [allChapters, levelFilter]);

  const activeChapter = useMemo(() => {
    const matched = visibleChapters.find((c) => c.title === selectedModule);
    if (matched) return matched;
    if (recent) {
      const recCh = visibleChapters.find((c) =>
        c.units.some((u) => u.id === recent.entry.unit),
      );
      if (recCh) return recCh;
    }
    return visibleChapters[0] || allChapters[0];
  }, [visibleChapters, selectedModule, recent, allChapters]);

  const isGlobalFiltering = !!(q.trim() || style || kit || time || dueOnly);
  const displayedUnits = isGlobalFiltering
    ? filtered
    : activeChapter?.units ?? [];

  const nextUnit = useMemo(() => {
    if (!displayedUnits.length) return undefined;
    return (
      displayedUnits.find((u) => !checkedSet.has(u.id)) || displayedUnits[0]
    );
  }, [displayedUnits, checkedSet]);

  const nextOrdinal = useMemo(() => {
    if (!nextUnit) return "01";
    const idx = displayedUnits.findIndex((u) => u.id === nextUnit.id);
    return String(Math.max(1, idx + 1)).padStart(2, "0");
  }, [displayedUnits, nextUnit]);

  const activeFilterCount =
    Number(Boolean(style)) +
    Number(Boolean(kit)) +
    Number(Boolean(time)) +
    Number(dueOnly);

  const levels = useMemo(() => {
    const set = new Set<number>();
    for (const c of allChapters) set.add(c.level);
    return [...set].sort((a, b) => a - b);
  }, [allChapters]);

  // Keyboard shortcuts: / (search), ArrowUp/ArrowDown (switch chapter), Enter (open), Esc (close)
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      const target = e.target as HTMLElement | null;
      const inField =
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT" ||
          target.isContentEditable);

      if (e.key === "Escape") {
        audioPreview.stop();
        if (previewUnit) {
          setPreviewUnit(null);
          return;
        }
        if (popoverOpen) {
          setPopoverOpen(false);
          return;
        }
        if (notebookOpen) {
          setNotebookOpen(false);
          return;
        }
        if (diagOpen) {
          setDiagOpen(false);
          return;
        }
        return;
      }

      if (e.key === "/" && !inField && !e.ctrlKey && !e.metaKey) {
        e.preventDefault();
        searchInputRef.current?.focus();
        return;
      }

      if (inField || notebookOpen || diagOpen || popoverOpen) return;

      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        if (!visibleChapters.length || !activeChapter) return;
        e.preventDefault();
        const curIdx = visibleChapters.findIndex(
          (c) => c.title === activeChapter.title,
        );
        const delta = e.key === "ArrowDown" ? 1 : -1;
        const nextIdx =
          (curIdx + delta + visibleChapters.length) % visibleChapters.length;
        setSelectedModule(visibleChapters[nextIdx].title);
        setPreviewUnit(null);
        return;
      }

      if (
        e.key === "Enter" &&
        target?.tagName !== "A" &&
        target?.tagName !== "BUTTON"
      ) {
        const chosen = previewUnit || nextUnit;
        if (chosen) {
          e.preventDefault();
          const href =
            root +
            "/" +
            chosen.id +
            (style ? "?style=" + encodeURIComponent(style) : "");
          navigate(href, {
            state: { ...resume, catalogSearch: params.toString() },
          });
        }
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [
    visibleChapters,
    activeChapter,
    previewUnit,
    nextUnit,
    popoverOpen,
    notebookOpen,
    diagOpen,
    style,
    resume,
    params,
    navigate,
    audioPreview,
  ]);

  const doneTotal = checkedSet.size;
  const totalCount = units.length || 350;
  const totalPct = Math.round((doneTotal / Math.max(1, totalCount)) * 100);

  function clearAllFilters() {
    setParams({}, { state: resume });
    scope("");
    suggest([]);
    setPopoverOpen(false);
  }

  return (
    <div className="calmSelfWorkspace">
      {/* 1. LEFT CHAPTER SIDEBAR (~292px, independent scroll) */}
      <aside className="calmSelfSidebar" aria-label="Danh mục 35 chương tự học">
        <div className="calmSidebarTop">
          <div className="calmSearchBox">
            <Search className="calmSearchIcon" aria-hidden="true" />
            <input
              ref={searchInputRef}
              type="search"
              aria-label="Tìm theo mục tiêu"
              placeholder="Tìm chương hoặc bài…"
              value={q}
              onChange={(e) => {
                suggest([]);
                update("search", e.target.value);
              }}
            />
            {q ? (
              <button
                type="button"
                className="calmSearchClear"
                aria-label="Xóa từ khóa"
                onClick={() => {
                  suggest([]);
                  update("search", "");
                }}
              >
                <X />
              </button>
            ) : (
              <kbd className="calmSearchKbd" aria-hidden="true">
                /
              </kbd>
            )}
          </div>

          <div
            className="calmLevelTabs"
            role="tablist"
            aria-label="Lọc theo cấp độ"
          >
            <button
              type="button"
              role="tab"
              aria-selected={levelFilter === "all"}
              onClick={() => setLevelFilter("all")}
            >
              Tất cả
            </button>
            {levels.map((lv) => (
              <button
                type="button"
                key={lv}
                role="tab"
                aria-selected={levelFilter === lv}
                onClick={() => setLevelFilter(lv)}
              >
                Cấp {lv}
              </button>
            ))}
          </div>
        </div>

        <nav className="calmChapterList" aria-label="Danh sách 35 chương">
          {visibleChapters.map((ch) => {
            const doneInCh = ch.units.filter((u) =>
              checkedSet.has(u.id),
            ).length;
            const isActive =
              !isGlobalFiltering && activeChapter?.title === ch.title;
            return (
              <button
                type="button"
                key={ch.title}
                className={"calmChapterItem" + (isActive ? " isActive" : "")}
                aria-current={isActive ? "true" : undefined}
                onClick={() => {
                  if (q) {
                    suggest([]);
                    update("search", "");
                  }
                  setSelectedModule(ch.title);
                  setPreviewUnit(null);
                }}
              >
                <span className="calmChapterName">{ch.title}</span>
                <span
                  className={
                    "calmChapterCount studioMono" +
                    (doneInCh === ch.units.length && doneInCh > 0
                      ? " isComplete"
                      : "")
                  }
                >
                  {doneInCh}/{ch.units.length}
                </span>
              </button>
            );
          })}
        </nav>

        <div className="calmSidebarFoot">
          <div className="calmTotalProgress">
            <div className="calmProgressLabelRow">
              <span>Tổng tiến độ</span>
              <strong className="studioMono">
                {doneTotal}/{totalCount} bài
              </strong>
            </div>
            <div className="calmProgressBar" aria-hidden="true">
              <span style={{ width: `${totalPct}%` }} />
            </div>
          </div>

          <button
            type="button"
            className="calmSidebarFootLink"
            onClick={() => setNotebookOpen(true)}
          >
            <span>
              {book
                ? `Sổ: ${book.profile} / ${book.project}`
                : "Hồ sơ & Sổ trên máy"}
            </span>
            <span aria-hidden="true">→</span>
          </button>

          <div className="calmSidebarSubLinks">
            <Link to={root + "/Z01.01"}>Tôi chưa từng dùng DAW</Link>
            <span aria-hidden="true">·</span>
            <button type="button" onClick={() => setDiagOpen(true)}>
              Kiểm tra trình độ
            </button>
          </div>
        </div>
      </aside>

      {/* 2. RIGHT MAIN READING STAGE (Centered max-width 820px, independent scroll) */}
      <div className="calmSelfMain">
        <div className="calmSelfColumn">
          {showWelcome && !isGlobalFiltering && (
            <div className="calmWelcomeStrip">
              <div className="calmWelcomeCopy">
                <span>Lần đầu mở FL Studio?</span>
                <Link to={root + "/Z01.01"}>
                  Bắt đầu lộ trình người mới →
                </Link>
                <span className="calmSepDot" aria-hidden="true">
                  ·
                </span>
                <button
                  type="button"
                  className="calmInlineTextBtn"
                  onClick={() => setDiagOpen(true)}
                >
                  Kiểm tra trình độ
                </button>
              </div>
              <button
                type="button"
                className="calmWelcomeDismiss"
                aria-label="Ẩn gợi ý người mới"
                onClick={() => setShowWelcome(false)}
              >
                <X />
              </button>
            </div>
          )}

          {/* Chapter / Search Header */}
          <div className="calmChapterHeader">
            <span className="calmChapterEyebrow studioMono">
              {isGlobalFiltering
                ? `KẾT QUẢ LỌC · ${filtered.length} BÀI HỌC`
                : `CẤP ${activeChapter?.level ?? 0} · CHƯƠNG ${String(activeChapter?.index ?? 1).padStart(2, "0")} · ${activeChapter?.units.length ?? 0} BÀI HỌC`}
            </span>
            <h1>
              {isGlobalFiltering
                ? q.trim()
                  ? `Tìm kiếm: “${q.trim()}”`
                  : "Bài học theo bộ lọc"
                : activeChapter?.title || "Tự học FL Studio"}
            </h1>
            <p className="calmChapterSummary">
              {isGlobalFiltering
                ? style
                  ? "Đang lọc 3 bài đổi lời đề theo phong cách (" + style + ")."
                  : "Nhấp một dòng để xem nhanh mục tiêu hoặc bấm Mở bài → để bắt đầu thực hành."
                : activeChapter?.units[0]?.listen ||
                  "Thực hành từng bước trong FL Studio với bài tự kiểm ngoại tuyến."}
            </p>
          </div>

          {/* Single Action Row (3 elements) */}
          <div className="calmChapterActions">
            <div className="calmActionsLeft">
              {nextUnit && (
                <Link
                  className="calmSelfPrimaryBtn"
                  to={
                    root +
                    "/" +
                    nextUnit.id +
                    (style ? "?style=" + encodeURIComponent(style) : "")
                  }
                  state={{ ...resume, catalogSearch: params.toString() }}
                >
                  <Play className="calmPlayIcon" aria-hidden="true" />
                  <span>
                    {recent && !isGlobalFiltering
                      ? `Tiếp tục ${recent.entry.unit}`
                      : `Học bài tiếp theo (${nextOrdinal})`}
                  </span>
                </Link>
              )}

              {activeChapter && (
                <button
                  type="button"
                  className={
                    "calmSelfAudioBtn" +
                    (audioPreview.playingId === "ch-" + activeChapter.code
                      ? " isPlaying"
                      : "")
                  }
                  onClick={() =>
                    audioPreview.toggle(
                      "ch-" + activeChapter.code,
                      activeChapter.level,
                    )
                  }
                >
                  {audioPreview.playingId === "ch-" + activeChapter.code ? (
                    <span className="calmMiniWaves" aria-hidden="true">
                      <i />
                      <i />
                      <i />
                    </span>
                  ) : (
                    <Music className="calmMusicIcon" aria-hidden="true" />
                  )}
                  <span>
                    {audioPreview.playingId === "ch-" + activeChapter.code
                      ? "Đang phát mẫu…"
                      : "Nghe mẫu chương"}
                  </span>
                </button>
              )}
            </div>

            <SelfStudyFilterPopover
              open={popoverOpen}
              onToggle={() => setPopoverOpen((v) => !v)}
              onClose={() => setPopoverOpen(false)}
              activeCount={activeFilterCount}
              style={style}
              kit={kit}
              time={time}
              dueOnly={dueOnly}
              onStyleChange={(v) => update("genre", v)}
              onKitChange={(v) => update("gear", v)}
              onTimeChange={(v) => update("minutes", v === "0" ? "" : v)}
              onDueOnlyChange={(checked) => update("due", checked ? "1" : "")}
              onClearAll={clearAllFilters}
              resume={resume}
            />
          </div>

          {/* Contextual notes when filters or practice search are active */}
          {time === 15 && (
            <p className="calmFilterNotice">
              Chỉ có 15 phút? <Link to={root + "/Z01.01"}>Mở Z01.01</Link>, kiểm
              tra đầu ra ở mức nhỏ rồi lưu nháp.
            </p>
          )}
          {style && (
            <p className="calmFilterNotice">
              Chỉ đổi lời đề của P01.01, A08.02 và A08.10. Để làm cả bài theo
              phong cách, mở{" "}
              <Link to="/learn/song">Làm bài nhạc đầu tiên</Link>.
            </p>
          )}
          {q.length >= 4 && (!!links.length || !!section) && (
            <section
              className="calmPracticeSuggest"
              aria-label="Gợi ý theo tình huống"
            >
              <div className="calmSuggestHead">
                <span className="calmDrawerEyebrow studioMono">
                  GỢI Ý THEO TÌNH HUỐNG
                </span>
                <label className="calmSuggestScope">
                  <span>Học phần</span>
                  <select
                    value={section}
                    onChange={(e) => {
                      suggest([]);
                      scope(e.target.value);
                    }}
                  >
                    <option value="">Toàn bộ giáo trình</option>
                    {allChapters.map((c) => (
                      <option key={c.code} value={c.code}>
                        {c.title}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <div className="calmSuggestList">
                {links.map((l) => (
                  <Link key={l.id} to={root + "/" + l.id}>
                    <strong>
                      {l.id} · {l.goal}
                    </strong>
                    <small>{l.check}</small>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {/* Playlist-style 1-Column Lesson List */}
          <div
            className="calmPlaylistWrap"
            key={isGlobalFiltering ? "filtered" : activeChapter?.code || "init"}
          >
            <div className="calmPlaylistHeadRow studioMono" aria-hidden="true">
              <span>BÀI HỌC</span>
              <span>THỜI LƯỢNG</span>
            </div>

            {displayedUnits.length === 0 ? (
              <div className="calmPlaylistEmpty">
                <p>Không có bài khớp với điều kiện hiện tại.</p>
                {activeFilterCount > 0 || q ? (
                  <button
                    type="button"
                    className="calmSelfGhostBtn"
                    onClick={clearAllFilters}
                  >
                    Xóa mọi bộ lọc
                  </button>
                ) : null}
              </div>
            ) : (
              <ul className="calmLessonRows">
                {displayedUnits.map((t, idx) => {
                  const isDone = checkedSet.has(t.id);
                  const isDue = dueUnitSet.has(t.id);
                  const isSelected = previewUnit?.id === t.id;
                  const href =
                    root +
                    "/" +
                    t.id +
                    (style ? "?style=" + encodeURIComponent(style) : "");
                  return (
                    <li
                      key={t.id}
                      className={
                        "calmLessonRow" +
                        (isSelected ? " isPreviewing" : "") +
                        (isGlobalFiltering ? " isFilterMatch" : "")
                      }
                      onClick={() => setPreviewUnit(t)}
                    >
                      <button
                        type="button"
                        className={"calmRowCheckBtn" + (isDone ? " isDone" : "")}
                        aria-pressed={isDone}
                        aria-label={
                          (isDone ? "Bỏ đánh dấu " : "Đánh dấu đã tự kiểm ") +
                          t.id
                        }
                        onClick={(e) => {
                          e.stopPropagation();
                          toggleQuickCheck(t.id);
                        }}
                      >
                        {isDone && <Check aria-hidden="true" />}
                      </button>

                      <span className="calmRowIndex studioMono">
                        {isGlobalFiltering
                          ? t.id
                          : String(idx + 1).padStart(2, "0")}
                      </span>

                      <div className="calmRowBody">
                        <strong className="calmRowTitle">{t.goal}</strong>
                        <span className="calmRowSub">{t.listen}</span>
                      </div>

                      <div className="calmRowMeta">
                        {isDue && (
                          <span className="calmDueText">Đến hạn ôn</span>
                        )}
                        <Link
                          id={"unit-" + t.id}
                          className="calmRowOpenBtn"
                          state={{ ...resume, catalogSearch: params.toString() }}
                          to={href}
                          onClick={(e) => {
                            e.stopPropagation();
                            try {
                              sessionStorage.setItem("catalog11", t.id);
                            } catch {
                              /* optional */
                            }
                          }}
                        >
                          <span className="srOnly">
                            {t.id} · {t.goal} ·{" "}
                          </span>
                          <span>Mở bài →</span>
                        </Link>
                        <span className="calmRowDuration studioMono">
                          {t.minutes}p
                        </span>
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        </div>
      </div>

      {/* 3. Slide-over Preview Drawer (~360px) */}
      <SelfStudyPreviewDrawer
        unit={previewUnit}
        checked={previewUnit ? checkedSet.has(previewUnit.id) : false}
        due={previewUnit ? dueUnitSet.has(previewUnit.id) : false}
        lastEntry={
          previewUnit
            ? rows.filter((r) => r.entry.unit === previewUnit.id).at(-1)
            : undefined
        }
        style={style}
        resume={resume}
        catalogSearch={params.toString()}
        isPlaying={
          previewUnit
            ? audioPreview.playingId === "unit-" + previewUnit.id
            : false
        }
        onTogglePlay={() => {
          if (previewUnit) {
            audioPreview.toggle("unit-" + previewUnit.id, previewUnit.level);
          }
        }}
        onToggleCheck={() => {
          if (previewUnit) toggleQuickCheck(previewUnit.id);
        }}
        onClose={() => {
          audioPreview.stop();
          setPreviewUnit(null);
        }}
      />

      {/* 4. Modals for Notebook & Diagnostic */}
      <SelfStudyNotebookModal
        open={notebookOpen}
        book={book}
        formNode={formNode}
        rows={rows}
        onCloseBook={onCloseBook}
        onClose={() => setNotebookOpen(false)}
        renderHistory={(row) => (
          <History key={row.entry.unit + row.revision} row={row} />
        )}
      />

      <SelfStudyDiagnosticModal
        open={diagOpen}
        diagnoses={diagnoses}
        units={units}
        onClose={() => setDiagOpen(false)}
      />
    </div>
  );
}

export const participationLabels = {
  solo: "Tự thực hiện · không có người khác",
  scenario: "Mô phỏng · chưa có phản hồi thực",
  collaboration: "Có người tham gia · tự khai, chưa xác minh",
};

export function History({ row: r }: { row: RecordEntry }) {
  const e = r.entry;
  return (
    <details>
      <summary>
        {e.unit} · {e.product} · {phases[e.state]} · đề {e.brief} · v
        {r.revision}
      </summary>
      {new Date(r.saved).toLocaleString("vi")} · Hỗ trợ {e.help}/3 ·{" "}
      {e.independent ? "Tự khai làm lại độc lập" : "Luyện tập"}
      <p>
        {e.style} {e.observation} ·{" "}
        {e.ratings
          .map(
            (n, i) =>
              scales[i]?.[0] +
              " " +
              (n === -1 ? "chưa rõ" : n === -2 ? "không áp dụng" : n),
          )
          .join(" / ")}
      </p>
      {e.participant && (
        <p>Hình thức tham gia · {participationLabels[e.participant]}</p>
      )}
      {e.works?.map((w, i) => (
        <p key={i}>
          {w.code} {w.name} · {w.location} {w.delivery} · {w.origin} · {w.first}{" "}
          → {w.final} ·{" "}
          {w.source === "listener"
            ? "Người nghe tự khai"
            : w.source === "scenario"
              ? "Mô phỏng"
              : "Tự nghe"}{" "}
          · {w.response} · {w.receipt}
          {w.approach_a && <> · Hướng A · {w.approach_a}</>}
          {w.approach_b && <> · Hướng B · {w.approach_b}</>}
        </p>
      ))}
      <p>
        Phiên bản đề và tiêu chí · {e.version === 91 ? "9.1" : "1"} ·{" "}
        {e.challenge === "week"
          ? "Một tuần"
          : e.challenge === "recall"
            ? "48 giờ"
            : "Luyện"}
      </p>
      {e.answers?.map((a) => (
        <p key={a.prompt}>
          {a.prompt} · {a.value}
        </p>
      ))}
      {e.handover}
      <p>
        {e.context} {e.marker} {e.choice} {e.reason} {e.result} {e.confidence}{" "}
        {e.feedback}
      </p>
      {e.files.map((f) => (
        <p key={f.slot}>
          {f.slot} · {f.seconds.toFixed(2)} s · {f.rate} Hz ·{" "}
          {f.digest.slice(0, 10)} <WaveFormat proof={f} />
        </p>
      ))}
      {e.timing}
    </details>
  );
}
