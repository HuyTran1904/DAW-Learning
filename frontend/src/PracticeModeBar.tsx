import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { ChevronDown } from "lucide-react";

export type PracticeTabId = "abx" | "drum" | "ear" | "chord" | "bass";

export const PRACTICE_TABS: readonly {
  id: PracticeTabId;
  to: string;
  label: string;
}[] = [
  { id: "abx", to: "/practice", label: "ABX · EQ" },
  { id: "drum", to: "/practice/clap", label: "Nhịp Clap & 12-Pad" },
  { id: "ear", to: "/practice/ear", label: "Luyện tai" },
  { id: "chord", to: "/practice/triad", label: "Hợp âm" },
  { id: "bass", to: "/practice/bass", label: "Bass 808" },
] as const;

const OTHER_EXERCISES = [
  { to: "/practice/clap", label: "Cân nhịp tiếng vỗ tay (bài chấm)" },
  { to: "/practice/triad", label: "Dựng hợp âm Đô trưởng (Piano Roll)" },
  { to: "/practice/bass", label: "Rút ngắn nốt bass (Piano Roll)" },
  { to: "/practice/ear", label: "Luyện tai quãng & hợp âm" },
  { to: "/studio/sound", label: "Phòng nghe nhạc cụ · A/B/X" },
  { to: "/studio", label: "Thực hành DAW 16 bước" },
  { to: "/studio/compare", label: "So sánh A/B tệp của tôi" },
  { to: "/progress/calendar", label: "Lịch luyện tập tuần này" },
] as const;

export function PracticeModeBar({
  activeTab,
  onSelectTab,
  topicLabel = "EQ · 2.5 kHz · Cân RMS",
}: {
  activeTab?: PracticeTabId;
  onSelectTab?: (tab: PracticeTabId) => void;
  topicLabel?: string;
}) {
  const { pathname } = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  const trackRef = useRef<HTMLDivElement>(null);
  const itemRefs = useRef<(HTMLElement | null)[]>([]);
  const dropRef = useRef<HTMLDivElement>(null);
  const [thumb, setThumb] = useState<{ left: number; width: number }>({
    left: 2,
    width: 78,
  });

  const resolvedTab: PracticeTabId =
    activeTab ??
    (PRACTICE_TABS.find((t) =>
      t.to === "/practice" ? pathname === "/practice" : pathname.startsWith(t.to),
    )?.id || "abx");

  const activeIdx = Math.max(
    0,
    PRACTICE_TABS.findIndex((t) => t.id === resolvedTab),
  );

  useLayoutEffect(() => {
    const measure = () => {
      const btn = itemRefs.current[activeIdx];
      if (!btn) return;
      setThumb({ left: btn.offsetLeft, width: btn.offsetWidth });
    };
    measure();
    window.addEventListener("resize", measure);
    return () => window.removeEventListener("resize", measure);
  }, [activeIdx]);

  useEffect(() => {
    if (!menuOpen) return;
    function onPointerDown(e: MouseEvent) {
      if (dropRef.current && !dropRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    }
    function onEsc(e: KeyboardEvent) {
      if (e.key === "Escape") setMenuOpen(false);
    }
    document.addEventListener("mousedown", onPointerDown);
    window.addEventListener("keydown", onEsc);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      window.removeEventListener("keydown", onEsc);
    };
  }, [menuOpen]);

  return (
    <div
      className="calmPracticeModeBar"
      role="navigation"
      aria-label="Chế độ luyện tập"
    >
      <div className="calmModeSegTrack" ref={trackRef} role="tablist">
        <span
          className="calmModeThumb"
          style={{
            width: `${thumb.width}px`,
            transform: `translateX(${thumb.left - 3}px)`,
          }}
          aria-hidden="true"
        />
        {PRACTICE_TABS.map((m, idx) =>
          onSelectTab ? (
            <button
              key={m.id}
              ref={(el) => {
                itemRefs.current[idx] = el;
              }}
              type="button"
              role="tab"
              aria-selected={idx === activeIdx}
              className={
                "calmModeSegItem" + (idx === activeIdx ? " isActive" : "")
              }
              onClick={() => onSelectTab(m.id)}
            >
              {m.label}
            </button>
          ) : (
            <Link
              key={m.id}
              ref={(el) => {
                itemRefs.current[idx] = el;
              }}
              to={m.to}
              className={
                "calmModeSegItem" + (idx === activeIdx ? " isActive" : "")
              }
              aria-current={idx === activeIdx ? "page" : undefined}
            >
              {m.label}
            </Link>
          ),
        )}
      </div>

      <div className="calmModeRightMeta">
        <span className="calmModeTopicPill studioMono">{topicLabel}</span>
        <div className="calmPracticeDropWrap" ref={dropRef}>
          <button
            type="button"
            className={"calmModeOtherBtn" + (menuOpen ? " isOpen" : "")}
            aria-expanded={menuOpen}
            aria-haspopup="menu"
            onClick={() => setMenuOpen((v) => !v)}
          >
            <span>Bài tập khác</span>
            <ChevronDown className="dropChevron" aria-hidden="true" />
          </button>
          {menuOpen && (
            <div className="calmPracticeDropMenu" role="menu">
              <span className="dropGroupEyebrow studioMono">
                BÀI TẬP &amp; PHÒNG NGHE KHÁC
              </span>
              {OTHER_EXERCISES.map((item) => (
                <Link
                  key={item.to}
                  to={item.to}
                  role="menuitem"
                  onClick={() => setMenuOpen(false)}
                >
                  {item.label}
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
