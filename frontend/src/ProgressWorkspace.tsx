import { useCallback, useEffect, useRef, useState } from "react";
import { CheckCircle2 } from "lucide-react";
import { inCheck } from "./ClapCheck";
import { request } from "./http";
import type { Calendar as CalendarData, Library } from "./models";
import { nextAction } from "./plan";
import { ProgressCalendarModal } from "./ProgressCalendarModal";
import { ProgressHeaderBar } from "./ProgressHeaderBar";
import { ProgressKpiRow } from "./ProgressKpiRow";
import { ProgressLogDock, type ProgressLogTab } from "./ProgressLogDock";
import { ProgressMasteryCard } from "./ProgressMasteryCard";
import { ProgressWeeklyAndBadges } from "./ProgressWeeklyAndBadges";
import "./styles/progress-calm.css";

interface ProgressWorkspaceProps {
  data: Library;
  refresh: () => void;
}

import {DawLedger} from "./DawLedger"
export function ProgressWorkspace({ data, refresh }: ProgressWorkspaceProps) {
  const [calendar, setCalendar] = useState<CalendarData>();
  const [activeTab, setActiveTab] = useState<ProgressLogTab>("clap");
  const [calendarOpen, setCalendarOpen] = useState(false);
  const [savingMinutes, setSavingMinutes] = useState(false);
  const [toast, setToast] = useState<string>("");
  const toastTimerRef = useRef<number | null>(null);

  const loadCalendar = useCallback(() => {
    let alive = true;
    request<CalendarData>("calendar?day=")
      .then((d) => {
        if (alive) setCalendar(d);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);

  useEffect(() => loadCalendar(), [loadCalendar, data.today, data.minutes]);

  useEffect(() => {
    return () => {
      if (toastTimerRef.current !== null) {
        window.clearTimeout(toastTimerRef.current);
      }
    };
  }, []);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    if (toastTimerRef.current !== null) {
      window.clearTimeout(toastTimerRef.current);
    }
    toastTimerRef.current = window.setTimeout(() => {
      setToast("");
      toastTimerRef.current = null;
    }, 2800);
  }, []);

  const handleAddMinutes = useCallback(async () => {
    if (savingMinutes) return;
    setSavingMinutes(true);
    try {
      const { total } = await request<{ total: number }>("minutes", "POST", {
        expected: data.today,
        skill: "",
        minutes: 15,
      });
      showToast(`Đã ghi +15 phút · Hôm nay ${total} phút`);
      refresh();
      request<CalendarData>("calendar?day=")
        .then(setCalendar)
        .catch(() => {});
    } catch {
      showToast("Chưa xác nhận. Kiểm tra lại tổng phút trước khi thử lại.");
      refresh();
    } finally {
      setSavingMinutes(false);
    }
  }, [savingMinutes, data.today, refresh, showToast]);

  // Keyboard shortcuts strictly ignored inside form inputs
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      const el = e.target as HTMLElement | null;
      if (
        el &&
        (el.tagName === "INPUT" ||
          el.tagName === "TEXTAREA" ||
          el.tagName === "SELECT" ||
          el.isContentEditable)
      ) {
        return;
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;

      const key = e.key.toLowerCase();
      if (key === "1") {
        e.preventDefault();
        setActiveTab("clap");
      } else if (key === "2") {
        e.preventDefault();
        setActiveTab("xp");
      } else if (key === "g") {
        e.preventDefault();
        void handleAddMinutes();
      } else if (key === "c") {
        e.preventDefault();
        setCalendarOpen((v) => !v);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [handleAddMinutes]);

  const plan = nextAction(data);
  const due = data.lessons.find((l) => l.due);
  const intent = plan.kind === "listen" ? { advance: true } : null;
  const latest = inCheck() ? undefined : data.results[0];
  const { clap_today, eq_today } = data.rewards;
  const completed = Number(clap_today) + eq_today;
  const remaining = 3 - eq_today;
  const nextStep =
    completed === 4
      ? "Đã xong khởi động. Mở lại sản phẩm khi sẵn sàng."
      : !clap_today
        ? "Đặt tiếng vỗ tay thứ hai vào phách 4."
        : `Còn ${remaining} lượt nghe. Đúng hay sai đều tính khi đã phát đủ ba bản.`;

  const doneSteps = data.lessons.filter((l) => l.steps === 3).length;
  const confirmedCount = data.lessons.filter((l) => l.confirmed).length;
  const dueCount = data.lessons.filter((l) => l.due).length;
  const todayMinutes = data.today ?? 0;

  return (
    <div className="calmProgressStage">
      <ProgressHeaderBar
        doneSteps={doneSteps}
        totalLessons={data.lessons.length}
        confirmedCount={confirmedCount}
        dueCount={dueCount}
        savingMinutes={savingMinutes}
        onOpenCalendar={() => setCalendarOpen(true)}
        onAddMinutes={() => void handleAddMinutes()}
      />

      <DawLedger/>
      <div className="prSplitWorkspace">
        {/* Left Column (~63%) — 3 Balanced Tiers */}
        <div className="prLeftColumn">
          <ProgressKpiRow
            data={data}
            completed={completed}
            todayMinutes={todayMinutes}
            nextStep={nextStep}
            plan={plan}
            intent={intent}
            latest={latest}
          />

          <ProgressMasteryCard lessons={data.lessons} due={due} />

          <ProgressWeeklyAndBadges
            calendar={calendar}
            rewards={data.rewards}
            fallbackWeekMinutes={data.minutes}
            onOpenCalendar={() => setCalendarOpen(true)}
          />
        </div>

        {/* Fixed Right Column (382px) — Practice & Logs Dock */}
        <ProgressLogDock
          rewards={data.rewards}
          results={data.results}
          activeTab={activeTab}
          onChangeTab={setActiveTab}
        />
      </div>

      <ProgressCalendarModal
        open={calendarOpen}
        calendar={calendar}
        onClose={() => setCalendarOpen(false)}
      />

      {toast && (
        <div className="prToast" role="status" aria-live="polite">
          <CheckCircle2 aria-hidden="true" />
          <span>{toast}</span>
        </div>
      )}
    </div>
  );
}
