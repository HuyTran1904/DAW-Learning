import { useEffect, useMemo, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Search,
  SlidersHorizontal,
  Piano,
  Headphones,
  Drum,
  AudioLines,
  Sparkles,
  BookOpen,
  CalendarDays,
  LibraryBig,
  CornerDownLeft,
  X,
} from "lucide-react";
import type { Lesson } from "./models";
import { plain } from "./Journey";

type ToolEntry = {
  id: string;
  title: string;
  subtitle: string;
  to: string;
  tag: string;
  kind: "tool";
};

const QUICK_TOOLS: ToolEntry[] = [
  {
    id: "tool-coach",
    title: "AI MixCoach & Audio Analyzer",
    subtitle: "Hỏi tiếng Việt, đo LUFS/Peak/Phổ và nghe ví dụ FL Studio",
    to: "/studio/analyze",
    tag: "Studio AI",
    kind: "tool",
  },
  {
    id: "tool-song",
    title: "Làm bài nhạc đầu tiên (10 chặng)",
    subtitle: "Đi từ ý tưởng nhịp, hợp âm, bass đến bản xuất hoàn chỉnh",
    to: "/learn/song",
    tag: "Dự án",
    kind: "tool",
  },
  {
    id: "tool-practice",
    title: "Luyện tập hằng ngày · Phân biệt EQ ABX & Drum Pad",
    subtitle: "Console luyện tai mù A/B/X, EQ thời gian thực và 12 phím trống",
    to: "/practice",
    tag: "Console",
    kind: "tool",
  },
  {
    id: "tool-clap",
    title: "Sửa tiếng clap vào trễ (Beat Sequencer)",
    subtitle: "Luyện cảm giác nhịp 100 BPM trên lưới 16 bước",
    to: "/practice/clap",
    tag: "Nhịp",
    kind: "tool",
  },
  {
    id: "tool-triad",
    title: "Piano Roll · Dựng hợp âm Đô trưởng",
    subtitle: "Xếp quãng 3 trưởng, quãng 5 đúng và nghe hòa âm",
    to: "/practice/triad",
    tag: "Hòa âm",
    kind: "tool",
  },
  {
    id: "tool-bass",
    title: "Piano Roll · Rút ngắn nốt Bass",
    subtitle: "Kiểm soát độ dài nốt trầm để groove gọn và sạch",
    to: "/practice/bass",
    tag: "Low-end",
    kind: "tool",
  },
  {
    id: "tool-ear",
    title: "Phòng Luyện tai chuyên sâu",
    subtitle: "Cao độ, quãng, hợp âm, nhịp swing, компрессор, stereo, reverb",
    to: "/practice/ear",
    tag: "Luyện tai",
    kind: "tool",
  },
  {
    id: "tool-studio",
    title: "Thực hành DAW (Pattern · Song · Piano Roll)",
    subtitle: "Mô phỏng luồng làm nhạc FL Studio ngay trên trình duyệt",
    to: "/studio",
    tag: "DAW",
    kind: "tool",
  },
  {
    id: "tool-stems",
    title: "Phân tích Stem & Trùng dải tần",
    subtitle: "Đo tương quan mức và dải tần giữa các bè nhạc cụ",
    to: "/studio/stems",
    tag: "Mixing",
    kind: "tool",
  },
  {
    id: "tool-compare",
    title: "Đối chiếu tham chiếu A/B & ABX",
    subtitle: "Cân mức âm lượng và thử mù bản phối với bài mẫu",
    to: "/studio/compare",
    tag: "Mastering",
    kind: "tool",
  },
  {
    id: "tool-start",
    title: "Buổi học đầu tiên với FL Studio",
    subtitle: "10 bước khởi động, gói ZIP mẫu và checklist tự kiểm tra",
    to: "/learn/start",
    tag: "Khởi động",
    kind: "tool",
  },
  {
    id: "tool-calendar",
    title: "Lịch học ngày & Tổng kết tuần/tháng",
    subtitle: "Quản lý quỹ phút luyện tập và theo dõi nhịp độ đều đặn",
    to: "/progress/calendar",
    tag: "Kế hoạch",
    kind: "tool",
  },
  {
    id: "tool-portfolio",
    title: "Portfolio & Hồ sơ dự án",
    subtitle: "Lưu trữ các cột mốc bản xuất và phiếu đối chiếu",
    to: "/studio/portfolio",
    tag: "Hồ sơ",
    kind: "tool",
  },
];

function iconForTool(id: string) {
  if (id.includes("coach") || id.includes("studio") || id.includes("stems"))
    return SlidersHorizontal;
  if (id.includes("triad") || id.includes("bass") || id.includes("practice"))
    return Piano;
  if (id.includes("ear")) return Headphones;
  if (id.includes("clap")) return Drum;
  if (id.includes("compare")) return AudioLines;
  if (id.includes("calendar")) return CalendarDays;
  if (id.includes("portfolio")) return LibraryBig;
  return Sparkles;
}

export function CommandPalette({ lessons }: { lessons: Lesson[] }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [cursor, setCursor] = useState(0);
  const dialogRef = useRef<HTMLDialogElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((prev) => !prev);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (!open) return;
    const node = dialogRef.current;
    if (!node) return;
    if (!node.open && typeof node.showModal === "function") node.showModal();
    const id = setTimeout(() => inputRef.current?.focus(), 0);
    return () => clearTimeout(id);
  }, [open]);

  const items = useMemo(() => {
    const q = plain(query);
    const matchedTools = QUICK_TOOLS.filter(
      (t) => !q || plain(t.title + " " + t.subtitle + " " + t.tag).includes(q),
    );
    const matchedLessons = lessons
      .filter(
        (l) =>
          !q ||
          plain(l.title + " " + l.objective + " " + l.level + " " + l.id).includes(
            q,
          ),
      )
      .slice(0, q ? 18 : 8)
      .map((l) => ({
        id: "lesson-" + l.id,
        title: l.title,
        subtitle: l.objective,
        to: "/learn/" + l.id,
        tag:
          l.confirmed
            ? "Có minh chứng"
            : l.due
              ? "Đến hạn ôn"
              : l.steps === 3
                ? "3/3 bước"
                : l.minutes + " phút",
        kind: "lesson" as const,
        confirmed: l.confirmed,
        due: l.due,
        steps: l.steps,
      }));
    return [...matchedTools.slice(0, q ? 8 : 5), ...matchedLessons];
  }, [lessons, query]);

  const activeIndex = items.length ? Math.min(cursor, items.length - 1) : 0;

  function pick(to: string) {
    setOpen(false);
    setQuery("");
    setCursor(0);
    navigate(to);
  }

  return (
    <>
      <button
        type="button"
        className="quickSearchBtn"
        aria-label="Tìm nhanh Studio"
        title="Tìm nhanh bài học và công cụ (Ctrl+K)"
        onClick={() => {
          setCursor(0);
          setOpen(true);
        }}
      >
        <Search aria-hidden="true" />
        <span>Tìm nhanh</span>
        <kbd aria-hidden="true">Ctrl K</kbd>
      </button>
      {open && (
        <dialog
          ref={dialogRef}
          className="auroraPalette"
        aria-label="Tìm nhanh bài học và công cụ Studio"
        onClose={() => setOpen(false)}
        onClick={(e) => {
          if (e.target === dialogRef.current) setOpen(false);
        }}
      >
        <div className="paletteShell">
          <div className="paletteSearch">
            <Search aria-hidden="true" />
            <input
              ref={inputRef}
              type="search"
              aria-label="Từ khóa tìm nhanh Studio"
              placeholder="Gõ tên bài học, kỹ năng, 808, EQ, Piano Roll (có hoặc không dấu)…"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setCursor(0);
              }}
              onKeyDown={(e) => {
                if (e.key === "ArrowDown" && items.length) {
                  e.preventDefault();
                  setCursor((c) => (c + 1) % items.length);
                } else if (e.key === "ArrowUp" && items.length) {
                  e.preventDefault();
                  setCursor((c) => (c - 1 + items.length) % items.length);
                } else if (e.key === "Enter" && items[activeIndex]) {
                  e.preventDefault();
                  pick(items[activeIndex].to);
                }
              }}
            />
            <button
              type="button"
              className="paletteClose"
              aria-label="Đóng hộp tìm nhanh"
              onClick={() => setOpen(false)}
            >
              <X aria-hidden="true" />
            </button>
          </div>
          <div className="paletteList" role="listbox" aria-label="Kết quả gợi ý">
            {!items.length && (
              <p className="paletteEmpty">
                Không khớp mục nào. Thử từ khóa ngắn hơn như <b>808</b>,{" "}
                <b>clap</b>, <b>mono</b>, <b>eq</b>.
              </p>
            )}
            {items.map((item, idx) => {
              const Icon =
                item.kind === "tool" ? iconForTool(item.id) : BookOpen;
              const selected = idx === activeIndex;
              return (
                <button
                  key={item.id}
                  type="button"
                  role="option"
                  aria-selected={selected}
                  className={
                    "paletteItem " +
                    item.kind +
                    (selected ? " selected" : "")
                  }
                  onMouseEnter={() => setCursor(idx)}
                  onClick={() => pick(item.to)}
                >
                  <span className="paletteIcon" aria-hidden="true">
                    <Icon />
                  </span>
                  <span className="paletteText">
                    <strong>{item.title}</strong>
                    <small>{item.subtitle}</small>
                  </span>
                  <span
                    className={
                      "paletteBadge" +
                      ("confirmed" in item && item.confirmed
                        ? " mint"
                        : "due" in item && item.due
                          ? " peach"
                          : "")
                    }
                  >
                    {item.tag}
                  </span>
                  <CornerDownLeft className="paletteEnter" aria-hidden="true" />
                </button>
              );
            })}
          </div>
          <footer className="paletteFooter">
            <span>↑↓ Di chuyển</span>
            <span>↵ Mở nhanh</span>
            <span>Esc Đóng</span>
            <small>{lessons.length} bài kỹ năng · 100% cục bộ</small>
          </footer>
        </div>
      </dialog>
      )}
    </>
  );
}
