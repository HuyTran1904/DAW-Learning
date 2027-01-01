import { useLayoutEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Clock, Music2 } from "lucide-react";

interface CompareSubNavProps {
  historyCount: number;
  busy: boolean;
  blindLocked: boolean;
  onLoadSamplePair: () => void;
  onOpenHistory: () => void;
}

const STUDIO_NAV_ITEMS = [
  { id: "hub", label: "Tổng quan", to: "/studio" },
  { id: "daw", label: "Bàn DAW", to: "/studio?view=daw" },
  { id: "analyze", label: "Mix Coach", to: "/studio/analyze" },
  { id: "compare", label: "Đối chiếu A/B", to: "/studio/compare" },
] as const;

export function CompareSubNav({
  historyCount,
  busy,
  blindLocked,
  onLoadSamplePair,
  onOpenHistory,
}: CompareSubNavProps) {
  const segRef = useRef<HTMLDivElement>(null);
  const [slider, setSlider] = useState({ left: 0, width: 0 });

  useLayoutEffect(() => {
    const sync = () => {
      const wrap = segRef.current;
      if (!wrap) return;
      const active = wrap.querySelector<HTMLElement>('[data-nav-id="compare"]');
      if (active) {
        setSlider({ left: active.offsetLeft, width: active.offsetWidth });
      }
    };
    sync();
    window.addEventListener("resize", sync);
    return () => window.removeEventListener("resize", sync);
  }, []);

  return (
    <header className="cmpSubNav" aria-label="Điều hướng cụm Studio">
      <nav
        className="cmpSubSeg"
        aria-label="Chuyển màn hình Studio"
        ref={segRef}
      >
        {slider.width > 0 && (
          <span
            className="cmpSubSlider"
            style={{
              transform: `translateX(${slider.left}px)`,
              width: `${slider.width}px`,
            }}
            aria-hidden="true"
          />
        )}
        {STUDIO_NAV_ITEMS.map((item) => {
          const isCurrent = item.id === "compare";
          return (
            <Link
              key={item.id}
              to={item.to}
              data-nav-id={item.id}
              aria-current={isCurrent ? "page" : undefined}
              className={isCurrent ? "isActive" : undefined}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="cmpSubActions">
        <button
          type="button"
          className="cmpQuietBtn"
          disabled={busy || blindLocked}
          onClick={onLoadSamplePair}
        >
          <Music2 aria-hidden="true" />
          <span>Thử cặp mẫu A/B</span>
        </button>

        <button
          type="button"
          className="cmpQuietBtn"
          disabled={blindLocked}
          title="Mở lịch sử phiên & nhập CSV ABX [H]"
          onClick={onOpenHistory}
        >
          <Clock aria-hidden="true" />
          <span>Lịch sử &amp; CSV</span>
          <span className="cmpCountBadge studioMono">{historyCount}</span>
        </button>
      </div>
    </header>
  );
}
