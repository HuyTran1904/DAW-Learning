import { useRef } from "react";
import { Link } from "react-router-dom";
import {
  ArrowLeft,
  BarChart3,
  Calendar as CalendarIcon,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

export function CalendarHeaderBar({
  day,
  today,
  weekStart,
  summaryOpen,
  busy,
  onSelectDay,
  onPrevMonth,
  onNextMonth,
  onToggleSummary,
}: {
  day: string;
  today: string;
  weekStart: string;
  summaryOpen: boolean;
  busy: boolean;
  onSelectDay: (iso: string) => void;
  onPrevMonth: () => void;
  onNextMonth: () => void;
  onToggleSummary: () => void;
}) {
  const dateInputRef = useRef<HTMLInputElement>(null);
  const year = day.slice(0, 4);
  const month = day.slice(5, 7);
  const isToday = day === today;

  function openPicker() {
    const input = dateInputRef.current;
    if (!input) return;
    try {
      if (typeof input.showPicker === "function") {
        input.showPicker();
        return;
      }
    } catch {
      // Fallback to focus/click when showPicker is unsupported or blocked.
    }
    input.focus();
    input.click();
  }

  return (
    <header className="calHeaderBar">
      <div className="calHeaderLeft">
        <Link className="calBackLink" to="/progress">
          <ArrowLeft size={14} aria-hidden="true" />
          <span>Tiến độ</span>
        </Link>
        <h1 className="calTitle">Lịch học</h1>
        <span className="calWeekPill">
          Tuần từ {weekStart} · Giờ Việt Nam
        </span>
      </div>

      <div className="calHeaderRight">
        <div className="calMonthNav" role="group" aria-label="Điều hướng tháng">
          <button
            type="button"
            className="calMonthArrow"
            onClick={onPrevMonth}
            disabled={busy}
            aria-label="Tháng trước"
            title="Tháng trước"
          >
            <ChevronLeft size={14} aria-hidden="true" />
          </button>

          <div className="calMonthPickerWrap">
            <button
              type="button"
              className="calMonthTrigger"
              onClick={openPicker}
              disabled={busy}
              title="Chọn ngày bất kỳ"
            >
              <CalendarIcon size={13} aria-hidden="true" />
              <span>
                Tháng {month} / {year}
              </span>
            </button>
            <input
              ref={dateInputRef}
              className="calHiddenDateInput"
              type="date"
              aria-label="Ngày tại Việt Nam"
              min="1900-01-01"
              max="9998-12-31"
              value={day}
              disabled={busy}
              onChange={(e) => {
                if (e.target.value) onSelectDay(e.target.value);
              }}
            />
          </div>

          <button
            type="button"
            className="calMonthArrow"
            onClick={onNextMonth}
            disabled={busy}
            aria-label="Tháng sau"
            title="Tháng sau"
          >
            <ChevronRight size={14} aria-hidden="true" />
          </button>
        </div>

        <button
          type="button"
          className={"calGhostBtn" + (isToday ? " isMuted" : "")}
          onClick={() => onSelectDay(today)}
          disabled={busy}
        >
          <span>Về hôm nay</span>
          <kbd>T</kbd>
        </button>

        <button
          type="button"
          className={"calGhostBtn calSummaryToggle" + (summaryOpen ? " isActive" : "")}
          onClick={onToggleSummary}
          aria-expanded={summaryOpen}
        >
          <BarChart3 size={13} aria-hidden="true" />
          <span>Tổng kết 8 tuần</span>
          <kbd>8</kbd>
        </button>
      </div>
    </header>
  );
}
