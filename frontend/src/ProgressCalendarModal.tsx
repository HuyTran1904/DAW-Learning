import { useEffect, useMemo } from "react";
import { Link } from "react-router-dom";
import { X } from "lucide-react";
import type { Calendar as CalendarData } from "./models";

interface ProgressCalendarModalProps {
  open: boolean;
  calendar?: CalendarData;
  onClose: () => void;
}

const WEEKDAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"] as const;

export function ProgressCalendarModal({
  open,
  calendar,
  onClose,
}: ProgressCalendarModalProps) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const { monthLabel, leadingBlanks, cells, totalMonthMinutes } = useMemo(() => {
    const todayStr =
      calendar?.today ||
      new Date(Date.now() + 7 * 3600000).toISOString().slice(0, 10);
    const [yrStr, moStr] = todayStr.split("-");
    const year = Number(yrStr) || 2027;
    const month = Number(moStr) || 1;
    const label = `${String(month).padStart(2, "0")}/${year}`;

    // Build month days either from API calendar.month or local month fallback
    const daysInMonth = new Date(Date.UTC(year, month, 0)).getUTCDate();
    const apiMap = new Map(
      (calendar?.month ?? []).map((d) => [d.date, d]),
    );
    const firstDow = new Date(Date.UTC(year, month - 1, 1)).getUTCDay();
    const blanks = firstDow === 0 ? 6 : firstDow - 1;

    let totalMins = 0;
    const dayCells = Array.from({ length: daysInMonth }, (_, i) => {
      const dayNum = i + 1;
      const iso = `${year}-${String(month).padStart(2, "0")}-${String(dayNum).padStart(2, "0")}`;
      const row = apiMap.get(iso);
      const actual = row?.actual ?? 0;
      totalMins += actual;
      return {
        iso,
        dayNum,
        actual,
        isToday: iso === todayStr,
      };
    });

    return {
      monthLabel: label,
      leadingBlanks: blanks,
      cells: dayCells,
      totalMonthMinutes: totalMins,
    };
  }, [calendar]);

  if (!open) return null;

  return (
    <div
      className="prModalOverlay"
      role="presentation"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="prModalCard"
        role="dialog"
        aria-modal="true"
        aria-label={`Lịch học & tổng kết tháng ${monthLabel}`}
      >
        <div className="prModalHead">
          <div>
            <h2>Lịch học &amp; tổng kết tháng {monthLabel}</h2>
            <p>Tính theo múi giờ Việt Nam (UTC+7)</p>
          </div>
          <button
            type="button"
            className="prModalCloseBtn"
            aria-label="Đóng lịch tháng"
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        <div className="prCalGridHead studioMono" aria-hidden="true">
          {WEEKDAYS.map((w) => (
            <span key={w}>{w}</span>
          ))}
        </div>

        <div className="prCalGrid">
          {Array.from({ length: leadingBlanks }, (_, i) => (
            <span key={`blank-${i}`} className="prCalBlank" aria-hidden="true" />
          ))}
          {cells.map((c) => (
            <div
              key={c.iso}
              className={`prCalDay studioMono${c.isToday ? " isToday" : ""}${c.actual > 0 ? " hasLog" : ""}`}
              title={`${c.iso}: ${c.actual} phút`}
            >
              <span>{c.dayNum}</span>
              {c.actual > 0 && <small>{c.actual}p</small>}
            </div>
          ))}
        </div>

        <div className="prModalFoot">
          <div className="prModalTotal">
            <span>Tổng tháng này:</span>
            <strong className="studioMono">{totalMonthMinutes} phút</strong>
          </div>

          <div className="prModalFootActions">
            <Link
              className="prGhostAction prArrowLink"
              to="/progress/calendar"
              onClick={onClose}
            >
              <span>Mở lịch chi tiết</span>
              <span className="prArrow" aria-hidden="true">
                →
              </span>
            </Link>
            <button
              type="button"
              className="prBtnChampagne prModalDoneBtn"
              onClick={onClose}
            >
              Đóng
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
