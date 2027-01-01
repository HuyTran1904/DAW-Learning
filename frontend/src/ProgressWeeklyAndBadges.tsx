import { CheckCircle2, Circle } from "lucide-react";
import type { Calendar as CalendarData, Summary } from "./models";

interface ProgressWeeklyAndBadgesProps {
  calendar?: CalendarData;
  rewards: Summary;
  fallbackWeekMinutes: number;
  onOpenCalendar: () => void;
}

const WEEK_LABELS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"] as const;
const ACHIEVEMENTS = [
  "Thực hành lần đầu",
  "Sửa đúng clap",
  "Ba ngày liên tiếp",
  "Trở lại đúng hẹn",
] as const;

export function ProgressWeeklyAndBadges({
  calendar,
  rewards,
  fallbackWeekMinutes,
  onOpenCalendar,
}: ProgressWeeklyAndBadgesProps) {
  const week = calendar?.week ?? [];
  const weekTotal = week.length
    ? week.reduce((sum, d) => sum + (d.actual ?? 0), 0)
    : fallbackWeekMinutes;
  const weeklyGoal = calendar?.target?.minutes || 105;
  const weekPct = weeklyGoal
    ? Math.min(100, Math.round((weekTotal / weeklyGoal) * 100))
    : 0;
  const peak = Math.max(45, ...week.map((d) => d.actual ?? 0));

  // Fallback today weekday index (Mon=0..Sun=6) in UTC+7 if calendar still loading
  const fallbackTodayIdx = (() => {
    const vn = new Date(Date.now() + 7 * 3600000);
    const day = vn.getUTCDay();
    return day === 0 ? 6 : day - 1;
  })();

  const unlockedCount = ACHIEVEMENTS.filter((name) =>
    rewards.achievements.includes(name),
  ).length;
  const achPct = Math.round((unlockedCount / ACHIEVEMENTS.length) * 100);

  return (
    <section
      className="prBottomSplit"
      aria-label="Nhịp độ tuần và thành tích"
    >
      {/* Left: Nhịp độ tuần này */}
      <article className="calm-card prWeeklyCard">
        <div className="prCardHeadRow">
          <div>
            <span className="prCardEyebrow">Nhịp độ tuần này</span>
            <strong className="prWeeklyTotal studioMono">
              {weekTotal} phút đã ghi nhận
            </strong>
          </div>
          <button
            type="button"
            className="prGhostAction prArrowLink"
            onClick={onOpenCalendar}
          >
            <span>Mở lịch</span>
            <span className="prArrow" aria-hidden="true">
              →
            </span>
          </button>
        </div>

        <div className="prWeekChart" aria-label="Biểu đồ 7 ngày trong tuần">
          {WEEK_LABELS.map((lbl, idx) => {
            const d = week[idx];
            const mins = d?.actual ?? 0;
            const isToday = calendar
              ? d?.date === calendar.today
              : idx === fallbackTodayIdx;
            const fillPct =
              mins > 0 ? Math.max(18, Math.min(100, Math.round((mins / peak) * 100))) : 0;

            return (
              <div
                key={lbl}
                className={`prWeekCol${isToday ? " isToday" : ""}${mins > 0 ? " hasMinutes" : ""}`}
                title={`${lbl}: ${mins} phút`}
              >
                <span className="prWeekMin studioMono">
                  {mins > 0 ? `${mins}p` : "–"}
                </span>
                <div className="prWeekBarTrack">
                  <span
                    className="prWeekBarFill"
                    style={{ height: `${fillPct}%` }}
                  />
                </div>
                <span className="prWeekLbl studioMono">{lbl}</span>
              </div>
            );
          })}
        </div>

        <div className="prWeeklyFooter studioMono">
          <span>Mục tiêu tuần · {weeklyGoal} phút</span>
          <strong>{weekPct}%</strong>
        </div>
      </article>

      {/* Right: Thành tích */}
      <article className="calm-card prBadgesCard">
        <div className="prCardHeadRow">
          <div>
            <span className="prCardEyebrow">Thành tích</span>
            <strong className="prBadgesTotal">
              <span className="studioMono">
                {unlockedCount}/{ACHIEVEMENTS.length}
              </span>{" "}
              cột mốc đã mở
            </strong>
          </div>
          <span className="prPctPill studioMono">{achPct}%</span>
        </div>

        <div className="prAchGrid">
          {ACHIEVEMENTS.map((name) => {
            const unlocked = rewards.achievements.includes(name);
            return (
              <div
                key={name}
                className={`prAchTile ${unlocked ? "ach-unlocked" : "ach-locked"}`}
              >
                <div className="prAchTop">
                  {unlocked ? (
                    <CheckCircle2 className="prAchIcon isDone" aria-hidden="true" />
                  ) : (
                    <Circle className="prAchIcon" aria-hidden="true" />
                  )}
                  <span className="prAchStatus">
                    {unlocked ? "Đã đạt" : "Chưa đạt"}
                  </span>
                </div>
                <strong className="prAchTitle">{name}</strong>
              </div>
            );
          })}
        </div>
      </article>
    </section>
  );
}
