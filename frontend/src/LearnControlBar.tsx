import { useEffect, useRef, useState, type RefObject } from "react";
import { Link } from "react-router-dom";
import { ChevronDown, Play, Search, X } from "lucide-react";
import { request } from "./http";
import { last } from "./studyMemory";
import { StudyHome } from "./StudyHome";
import type { Lesson, Library, RecordEntry, UnitCard } from "./models";
import {
  summarizeDepth91Catalog,
  type Depth91GroupSummary,
  type LearnViewMode,
} from "./learnDomain";

const SUPPORT_LINKS = [
  ["/learn/self", "Tự làm nhạc"],
  ["/learn/song", "Làm bài nhạc đầu tiên"],
  ["/learn/start", "Buổi học đầu tiên"],
  ["/learn/check", "Khảo sát kiến thức"],
  ["/studio/analyze?workshops=1", "Lộ trình theo dòng nhạc"],
  ["/learn/course", "Giáo trình của tôi"],
] as const;

export function LearnControlBar({
  data,
  resumeLesson,
  dueCount,
  dueOnly,
  onToggleDueOnly,
  onOpenLesson,
  query,
  onQueryChange,
  searchInputRef,
  viewMode,
  onViewModeChange,
}: {
  data?: Library;
  resumeLesson?: Lesson;
  dueCount: number;
  dueOnly: boolean;
  onToggleDueOnly: () => void;
  onOpenLesson: (id: string) => void;
  query: string;
  onQueryChange: (q: string) => void;
  searchInputRef: RefObject<HTMLInputElement | null>;
  viewMode: LearnViewMode;
  onViewModeChange: (mode: LearnViewMode) => void;
}) {
  const [supportOpen, setSupportOpen] = useState(false);
  const [catalogOpen, setCatalogOpen] = useState(false);
  const [catalogGroups, setCatalogGroups] = useState<Depth91GroupSummary[]>(() =>
    summarizeDepth91Catalog([], new Set()),
  );
  const [catalogTotal, setCatalogTotal] = useState(350);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!supportOpen) return;
    function onPointerDown(e: MouseEvent) {
      if (
        dropdownRef.current &&
        !dropdownRef.current.contains(e.target as Node)
      ) {
        setSupportOpen(false);
      }
    }
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") setSupportOpen(false);
    }
    window.addEventListener("mousedown", onPointerDown);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onPointerDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [supportOpen]);

  useEffect(() => {
    if (!catalogOpen) return;
    let live = true;
    const saved = last();
    Promise.all([
      request<UnitCard[]>("self/index").catch(() => [] as UnitCard[]),
      saved.book
        ? request<RecordEntry[]>("self/read", "POST", saved.book).catch(
            () => [] as RecordEntry[],
          )
        : Promise.resolve([] as RecordEntry[]),
    ]).then(([units, entries]) => {
      if (!live || !units.length) return;
      const checkedSet = new Set(
        entries
          .filter((r) => r.entry.state === "checked" && r.entry.brief === 1)
          .map((r) => r.entry.unit),
      );
      setCatalogTotal(units.length);
      setCatalogGroups(summarizeDepth91Catalog(units, checkedSet));
    });

    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") setCatalogOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => {
      live = false;
      window.removeEventListener("keydown", onKey);
    };
  }, [catalogOpen]);

  return (
    <>
      <div
        className="learnControlBar"
        role="region"
        aria-label="Điều khiển hành trình"
      >
        <div className="learnControlLeft">
          <h1 className="learnHeading">Hành trình của tôi</h1>

          {resumeLesson && (
            <button
              type="button"
              className="learnChampagneBtn learnContinueBtn"
              onClick={() => onOpenLesson(resumeLesson.id)}
              title={`Tiếp tục bài: ${resumeLesson.title}`}
            >
              <span className="btnSheen" aria-hidden="true" />
              <Play className="btnPlayIcon" aria-hidden="true" />
              <span className="learnContinueLabel">
                Tiếp tục · {resumeLesson.title}
              </span>
              <span className="btnArrow" aria-hidden="true">
                →
              </span>
            </button>
          )}

          <button
            type="button"
            className={
              "learnDueBadgeBtn" +
              (dueOnly ? " isActive" : "") +
              (dueCount > 0 ? " hasDue" : "")
            }
            aria-pressed={dueOnly}
            onClick={onToggleDueOnly}
            title={
              dueCount > 0
                ? "Lọc nhanh các kỹ năng đến hạn ôn hôm nay"
                : "Hiện chưa có kỹ năng đến hạn ôn"
            }
          >
            <i className="learnPulseLed" aria-hidden="true" />
            <span>
              Cần ôn · <b className="studioMono">{dueCount}</b>
            </span>
          </button>
        </div>

        <div className="learnControlRight">
          <div className="learnSearchWrap">
            <Search className="learnSearchIcon" aria-hidden="true" />
            <input
              ref={searchInputRef}
              aria-label="Tìm bài"
              type="search"
              placeholder="Tìm bài không dấu…"
              value={query}
              onChange={(e) => onQueryChange(e.target.value)}
            />
            {query ? (
              <button
                type="button"
                className="learnSearchClear"
                aria-label="Xóa từ khóa"
                onClick={() => onQueryChange("")}
              >
                <X />
              </button>
            ) : (
              <kbd className="learnSearchHint" aria-hidden="true">
                /
              </kbd>
            )}
          </div>

          <div
            className="learnSegmented"
            role="tablist"
            aria-label="Chế độ xem lộ trình"
          >
            <span
              className="learnSegmentThumb"
              style={{
                transform:
                  viewMode === "list" ? "translateX(100%)" : "translateX(0%)",
              }}
              aria-hidden="true"
            />
            <button
              type="button"
              role="tab"
              aria-selected={viewMode === "map"}
              className={
                "learnSegmentBtn" + (viewMode === "map" ? " isActive" : "")
              }
              onClick={() => onViewModeChange("map")}
            >
              Bản đồ 65 kỹ năng
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={viewMode === "list"}
              className={
                "learnSegmentBtn" + (viewMode === "list" ? " isActive" : "")
              }
              onClick={() => onViewModeChange("list")}
            >
              Danh sách theo tầng
            </button>
          </div>

          <button
            type="button"
            className="learnSecondaryBtn"
            onClick={() => setCatalogOpen(true)}
          >
            Mục lục {catalogTotal} bài
          </button>

          <div className="learnSupportDropdown" ref={dropdownRef}>
            <button
              type="button"
              className={
                "learnSecondaryBtn learnSupportTrigger" +
                (supportOpen ? " isOpen" : "")
              }
              aria-expanded={supportOpen}
              aria-haspopup="menu"
              onClick={() => setSupportOpen((v) => !v)}
            >
              <span>Bổ trợ</span>
              <ChevronDown className="learnChevron" aria-hidden="true" />
            </button>

            <div
              className={"learnSupportMenu" + (supportOpen ? " isOpen" : "")}
              role="menu"
              aria-label="Công cụ học tập bổ trợ"
              onClick={(e) => {
                if ((e.target as HTMLElement).closest("a")) {
                  setSupportOpen(false);
                }
              }}
            >
              {data && (
                <div className="learnSupportQuickStudy">
                  <small className="learnSupportSectionTitle">
                    LỐI TẮT TỰ HỌC &amp; NỀN TẢNG
                  </small>
                  <StudyHome data={data} compact />
                </div>
              )}
              {SUPPORT_LINKS.map(([to, label]) => (
                <Link
                  key={to}
                  to={to}
                  role="menuitem"
                  className="learnSupportItem"
                  tabIndex={supportOpen ? 0 : -1}
                  onClick={() => setSupportOpen(false)}
                >
                  <span>{label}</span>
                  <span className="supportItemArrow" aria-hidden="true">
                    →
                  </span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      </div>

      {catalogOpen && (
        <div
          className="learnModalBackdrop"
          role="presentation"
          onClick={() => setCatalogOpen(false)}
        >
          <div
            className="learnCatalogModal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="depth91ModalTitle"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="learnModalHead">
              <div>
                <small className="learnModalEyebrow">
                  KHO HỌC LIỆU DEPTH91
                </small>
                <h2 id="depth91ModalTitle">
                  Mục lục {catalogTotal} bài thực hành
                </h2>
              </div>
              <button
                type="button"
                className="learnModalCloseIcon"
                aria-label="Đóng mục lục"
                onClick={() => setCatalogOpen(false)}
              >
                <X />
              </button>
            </div>

            <div className="learnCatalogGrid">
              {catalogGroups.map((grp) => (
                <Link
                  key={grp.id}
                  to={`/learn/self/${grp.firstUnitId}`}
                  className="learnCatalogDomainCard"
                  data-domain={grp.domain}
                  onClick={() => setCatalogOpen(false)}
                >
                  <strong>
                    {grp.range} · {grp.title}
                  </strong>
                  <span className="studioMono">
                    {grp.total} bài · {grp.checked}/{grp.total} đã tự kiểm
                  </span>
                </Link>
              ))}
            </div>

            <div className="learnModalActions">
              <Link
                to="/learn/self"
                className="learnSecondaryBtn"
                onClick={() => setCatalogOpen(false)}
              >
                Mở toàn bộ mục lục →
              </Link>
              <button
                type="button"
                className="learnChampagneBtn"
                onClick={() => setCatalogOpen(false)}
              >
                <span className="btnSheen" aria-hidden="true" />
                <span>Đóng mục lục</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
