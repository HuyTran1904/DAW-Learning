import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { CalendarHeaderBar } from "./CalendarHeaderBar";
import { CalendarMonthGrid } from "./CalendarMonthGrid";
import { CalendarWeeklyBar, type WeekBarPoint } from "./CalendarWeeklyBar";
import {
  CalendarDayDetailDock,
  type AccordionKey,
  type DockTab,
} from "./CalendarDayDetailDock";
import { request } from "./http";
import type { Calendar as CalendarData } from "./models";
import "./styles/progress-calendar-calm.css";

function shiftIsoDay(iso: string, deltaDays: number): string {
  const dt = new Date(iso + "T12:00:00Z");
  dt.setUTCDate(dt.getUTCDate() + deltaDays);
  const year = dt.getUTCFullYear();
  if (year < 1900 || year > 9998) return iso;
  return dt.toISOString().slice(0, 10);
}

function shiftIsoMonth(iso: string, deltaMonths: number): string {
  const year = Number(iso.slice(0, 4));
  const month = Number(iso.slice(5, 7)) - 1;
  const day = Number(iso.slice(8, 10));
  const target = new Date(Date.UTC(year, month + deltaMonths, 1, 12));
  const maxDay = new Date(
    Date.UTC(target.getUTCFullYear(), target.getUTCMonth() + 1, 0, 12),
  ).getUTCDate();
  target.setUTCDate(Math.min(day, maxDay));
  const nextYear = target.getUTCFullYear();
  if (nextYear < 1900 || nextYear > 9998) return iso;
  return target.toISOString().slice(0, 10);
}

function parseCsvLine(line: string): string[] {
  const cells: string[] = [];
  let cur = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        cur += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === "," && !inQuotes) {
      cells.push(cur.trim());
      cur = "";
    } else {
      cur += ch;
    }
  }
  cells.push(cur.trim());
  return cells;
}

function parseEightWeeksCsv(
  raw: string,
  currentWeekStart: string,
  currentWeekMinutes: number,
  currentTargetMinutes: number,
): WeekBarPoint[] {
  const byMonday = new Map<string, { target: number; recorded: number }>();
  const cleaned = raw.replace(/^\uFEFF/, "").trim();
  if (cleaned) {
    const lines = cleaned.split(/\r?\n/).slice(1);
    for (const line of lines) {
      if (!line.trim()) continue;
      const cols = parseCsvLine(line);
      if (cols.length < 5) continue;
      const [monday, , metric, targetRaw, recordedRaw] = cols;
      const isMinutesRow = metric.toLowerCase().includes("phút");
      if (!byMonday.has(monday) || isMinutesRow) {
        byMonday.set(monday, {
          target: Number(targetRaw) || 0,
          recorded: Number(recordedRaw) || 0,
        });
      }
    }
  }

  if (!currentWeekStart) return [];
  const points: WeekBarPoint[] = [];
  for (let offset = 7; offset >= 0; offset -= 1) {
    const monday = shiftIsoDay(currentWeekStart, -offset * 7);
    const csvRow = byMonday.get(monday);
    const isCurrent = offset === 0;
    points.push({
      monday,
      label: isCurrent ? "Tuần này" : `T-${offset}`,
      recorded: isCurrent
        ? Math.max(currentWeekMinutes, csvRow?.recorded ?? 0)
        : (csvRow?.recorded ?? 0),
      target: isCurrent
        ? Math.max(currentTargetMinutes, csvRow?.target ?? 0)
        : (csvRow?.target ?? 0),
      isCurrent,
    });
  }
  return points;
}

function isEditableTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return (
    tag === "INPUT" ||
    tag === "TEXTAREA" ||
    tag === "SELECT" ||
    target.isContentEditable
  );
}

export function Calendar({ refresh }: { refresh: () => void }) {
  const [params, setParams] = useSearchParams();
  const selectedParam = params.get("day") || "";
  const [data, setData] = useState<CalendarData>();
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const [dockTab, setDockTab] = useState<DockTab>("plan");
  const [openSection, setOpenSection] = useState<AccordionKey>(null);
  const [summaryOpen, setSummaryOpen] = useState(false);
  const [weekHistory, setWeekHistory] = useState<WeekBarPoint[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  const choose = useCallback(
    (iso: string) => {
      if (!iso) {
        setParams({});
        return;
      }
      setParams({ day: iso });
    },
    [setParams],
  );

  const loadDay = useCallback(async (targetDay: string) => {
    const next = await request<CalendarData>(
      "calendar?day=" + encodeURIComponent(targetDay),
    );
    setData(next);
    return next;
  }, []);

  useEffect(() => {
    let alive = true;
    loadDay(selectedParam)
      .then(() => {
        if (alive) setStatus("");
      })
      .catch(() => {
        if (alive) setStatus("Không mở được ngày này.");
      });
    return () => {
      alive = false;
    };
  }, [selectedParam, loadDay]);

  const activeDay = data?.selected ?? "";
  const weekStart = data?.week[0]?.date ?? "";
  const activeWeekMinutes =
    data?.week.reduce((sum, row) => sum + (row.actual || 0), 0) ?? 0;
  const activeTargetMinutes = data?.target.minutes ?? 0;

  useEffect(() => {
    if (!summaryOpen || !activeDay) return;
    let alive = true;
    setHistoryLoading(true);
    fetch("/api/v1/calendar/csv?day=" + encodeURIComponent(activeDay))
      .then((res) => (res.ok ? res.text() : ""))
      .then((csv) => {
        if (alive) {
          setWeekHistory(
            parseEightWeeksCsv(
              csv,
              weekStart,
              activeWeekMinutes,
              activeTargetMinutes,
            ),
          );
        }
      })
      .catch(() => {
        if (alive) {
          setWeekHistory(
            parseEightWeeksCsv(
              "",
              weekStart,
              activeWeekMinutes,
              activeTargetMinutes,
            ),
          );
        }
      })
      .finally(() => {
        if (alive) setHistoryLoading(false);
      });
    return () => {
      alive = false;
    };
  }, [summaryOpen, activeDay, weekStart, activeWeekMinutes, activeTargetMinutes]);

  useEffect(() => {
    if (!data) return;
    const currentDay = data.selected;
    const todayIso = data.today;

    function onKeyDown(e: KeyboardEvent) {
      if (e.metaKey || e.ctrlKey || e.altKey || isEditableTarget(e.target)) {
        return;
      }
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        choose(shiftIsoDay(currentDay, -1));
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        choose(shiftIsoDay(currentDay, 1));
      } else if (e.key === "t" || e.key === "T") {
        e.preventDefault();
        choose(todayIso);
      } else if (e.key === "1") {
        e.preventDefault();
        setDockTab("plan");
        setOpenSection(null);
      } else if (e.key === "2") {
        e.preventDefault();
        setDockTab("journal");
        setOpenSection((prev) => prev ?? (currentDay <= todayIso ? "journal" : "plan"));
      } else if (e.key === "8") {
        e.preventDefault();
        setSummaryOpen((prev) => !prev);
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [data, choose]);

  if (!data) {
    return (
      <div className="calmCalendarWorkstation isLoading">
        {status ? (
          <div className="calLoadCard calmCard">
            <p>{status}</p>
            <button
              type="button"
              className="calPrimaryCta"
              onClick={() => choose("")}
            >
              Về hôm nay
            </button>
          </div>
        ) : (
          <div className="calLoadCard calmCard">
            <p>Đang mở lịch học…</p>
          </div>
        )}
      </div>
    );
  }

  const day = data.selected;
  const todayISO = data.today;
  const current = data.month.find((row) => row.date === day) ?? {
    date: day,
    budget: null,
    actual: null,
    note: "",
    exports: [],
  };
  const weekMinutes = data.week.reduce((sum, row) => sum + (row.actual || 0), 0);

  async function save(action: "journal" | "plan" | "target", item: unknown) {
    setBusy(true);
    setStatus("Đang lưu…");
    try {
      await request("calendar/" + action + "?day=" + day, "PUT", item);
      await loadDay(day);
      refresh();
      setStatus("Đã lưu thay đổi");
    } catch {
      setStatus(
        "Chưa lưu. Kiểm tra quỹ phút, số phút đã gắn bài và thay đổi ở tab khác.",
      );
    } finally {
      setBusy(false);
    }
  }

  function handleQuickLog15() {
    if (day > todayISO || busy) return;
    const nextMinutes = Math.min(1440, (current.actual ?? 0) + 15);
    void save("journal", {
      actual: nextMinutes,
      note: current.note,
      expected: current.actual,
      expected_note: current.note,
    });
  }

  function handleTabChange(next: DockTab) {
    setDockTab(next);
    if (next === "journal") {
      setOpenSection((prev) => prev ?? (day <= todayISO ? "journal" : "plan"));
    } else {
      setOpenSection(null);
    }
  }

  function handleToggleSection(key: Exclude<AccordionKey, null>) {
    if (dockTab !== "journal") {
      setDockTab("journal");
      setOpenSection(key);
      return;
    }
    setOpenSection((prev) => (prev === key ? null : key));
  }

  return (
    <div className="calmCalendarWorkstation">
      <CalendarHeaderBar
        day={day}
        today={data.today}
        weekStart={data.week[0]?.date ?? day}
        summaryOpen={summaryOpen}
        busy={busy}
        onSelectDay={choose}
        onPrevMonth={() => choose(shiftIsoMonth(day, -1))}
        onNextMonth={() => choose(shiftIsoMonth(day, 1))}
        onToggleSummary={() => setSummaryOpen((prev) => !prev)}
      />

      <div className="calSplitStage">
        <div className="calLeftCol">
          <CalendarMonthGrid
            month={data.month}
            week={data.week}
            selected={day}
            today={data.today}
            dailyGoal={data.plan.total}
            hasSelectedPlan={data.blocks.length > 0 || data.reviews.length > 0}
            busy={busy}
            onSelectDay={choose}
          />

          <CalendarWeeklyBar
            day={day}
            today={data.today}
            weekMinutes={weekMinutes}
            targetMinutes={data.target.minutes}
            goal={data.plan.goal}
            measures={data.measures}
            summaryOpen={summaryOpen}
            weekHistory={weekHistory}
            historyLoading={historyLoading}
            busy={busy}
            onQuickLog15={handleQuickLog15}
          />
        </div>

        <CalendarDayDetailDock
          data={data}
          current={current}
          dockTab={dockTab}
          openSection={openSection}
          busy={busy}
          status={status}
          onChangeTab={handleTabChange}
          onToggleSection={handleToggleSection}
          onSave={save}
          onQuickLog15={handleQuickLog15}
        />
      </div>
    </div>
  );
}
