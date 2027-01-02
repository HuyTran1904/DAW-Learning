import type { Day } from "./models";

const WEEKDAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"] as const;

type GridCell = {
  date: string;
  dayNum: number;
  inMonth: boolean;
  actual: number | null;
  budget: number | null;
  hasExports: boolean;
};

function addIsoDays(iso: string, delta: number): string {
  const dt = new Date(iso + "T12:00:00Z");
  dt.setUTCDate(dt.getUTCDate() + delta);
  return dt.toISOString().slice(0, 10);
}

function buildMonthMatrix(month: Day[], week: Day[]): GridCell[] {
  if (month.length === 0) return [];
  const weekLookup = new Map(week.map((row) => [row.date, row]));
  const first = month[0].date;
  const last = month[month.length - 1].date;
  const firstDow = (new Date(first + "T12:00:00Z").getUTCDay() + 6) % 7;
  const lastDow = (new Date(last + "T12:00:00Z").getUTCDay() + 6) % 7;

  const cells: GridCell[] = [];

  for (let offset = firstDow; offset > 0; offset -= 1) {
    const iso = addIsoDays(first, -offset);
    const ref = weekLookup.get(iso);
    cells.push({
      date: iso,
      dayNum: Number(iso.slice(-2)),
      inMonth: false,
      actual: ref?.actual ?? null,
      budget: ref?.budget ?? null,
      hasExports: (ref?.exports.length ?? 0) > 0,
    });
  }

  for (const row of month) {
    cells.push({
      date: row.date,
      dayNum: Number(row.date.slice(-2)),
      inMonth: true,
      actual: row.actual,
      budget: row.budget,
      hasExports: row.exports.length > 0,
    });
  }

  const trailing = (6 - lastDow) % 7;
  for (let offset = 1; offset <= trailing; offset += 1) {
    const iso = addIsoDays(last, offset);
    const ref = weekLookup.get(iso);
    cells.push({
      date: iso,
      dayNum: Number(iso.slice(-2)),
      inMonth: false,
      actual: ref?.actual ?? null,
      budget: ref?.budget ?? null,
      hasExports: (ref?.exports.length ?? 0) > 0,
    });
  }

  return cells;
}

export function CalendarMonthGrid({
  month,
  week,
  selected,
  today,
  dailyGoal,
  hasSelectedPlan,
  busy,
  onSelectDay,
}: {
  month: Day[];
  week: Day[];
  selected: string;
  today: string;
  dailyGoal: number;
  hasSelectedPlan: boolean;
  busy: boolean;
  onSelectDay: (iso: string) => void;
}) {
  const cells = buildMonthMatrix(month, week);
  const monthNum = Number(selected.slice(5, 7));
  const yearNum = selected.slice(0, 4);
  const activeDow = (new Date(selected + "T12:00:00Z").getUTCDay() + 6) % 7;
  const safeGoal = Math.max(15, dailyGoal || 45);

  return (
    <section className="calMonthCard calmCard" aria-label="Lịch tháng">
      <div className="calMonthHead">
        <div className="calMonthTitleGroup">
          <h2 className="calMonthTitle">
            Tháng {monthNum}, {yearNum}
          </h2>
          <span className="calMonthHint">
            · Bấm ngày để xem kế hoạch chi tiết
          </span>
        </div>

        <div className="calLegend" aria-hidden="true">
          <span className="calLegendItem">
            <i className="calDot calDotPlan" />
            Có bài ôn / kế hoạch
          </span>
          <span className="calLegendItem">
            <i className="calDot calDotLogged" />
            Đã ghi phút
          </span>
        </div>
      </div>

      <div className="calWeekdayRow" aria-hidden="true">
        {WEEKDAYS.map((dayName, idx) => (
          <span
            key={dayName}
            className={"calWeekdayCell" + (idx === activeDow ? " isActiveDow" : "")}
          >
            {dayName}
          </span>
        ))}
      </div>

      <div className="calDaysGrid" role="grid" aria-label={`Lịch tháng ${monthNum} năm ${yearNum}`}>
        {cells.map((cell) => {
          const mins = cell.actual ?? 0;
          const logged = cell.actual != null && cell.actual > 0;
          const isSelected = cell.date === selected;
          const isToday = cell.date === today;
          const hasPlan =
            (cell.budget != null && cell.budget > 0) ||
            cell.hasExports ||
            (isSelected && hasSelectedPlan);
          const heat =
            mins >= 60 ? 4 : mins >= 30 ? 3 : mins >= 15 ? 2 : mins > 0 ? 1 : 0;
          const fillPct = logged
            ? Math.max(12, Math.min(100, Math.round((mins / safeGoal) * 100)))
            : 0;

          return (
            <button
              key={cell.date}
              type="button"
              disabled={busy}
              data-heat={heat}
              aria-current={isSelected ? "date" : undefined}
              aria-label={`Ngày ${cell.date}${isToday ? ", hôm nay" : ""}${
                logged ? `, đã ghi ${mins} phút` : ", chưa ghi phút"
              }`}
              className={[
                "calDayCell",
                cell.inMonth ? "isInMonth" : "isOutsideMonth",
                isToday ? "isToday" : "",
                isSelected ? "isSelected" : "",
                logged ? "isLogged" : "",
              ]
                .filter(Boolean)
                .join(" ")}
              onClick={() => onSelectDay(cell.date)}
            >
              <span className="calDayTop">
                <span className="calDayNum">{cell.dayNum}</span>
                <span className="calDayBadges">
                  {isToday && <span className="calTodayTag">Hôm nay</span>}
                  {logged && <i className="calDot calDotLogged" aria-hidden="true" />}
                  {!logged && hasPlan && (
                    <i className="calDot calDotPlan" aria-hidden="true" />
                  )}
                </span>
              </span>

              <span className="calDayBottom">
                {logged ? (
                  <>
                    <span className="calDayMinutes">{mins}p</span>
                    <span className="calDayFillTrack" aria-hidden="true">
                      <span
                        className="calDayFillBar"
                        style={{ width: `${fillPct}%` }}
                      />
                    </span>
                  </>
                ) : (
                  <span className="calDayEmpty" aria-hidden="true">
                    ·
                  </span>
                )}
              </span>
            </button>
          );
        })}
      </div>

      <footer className="calMonthFootnote">
        <span>Dòng dưới mỗi ô là số phút tự ghi · Dấu · là chưa ghi.</span>
        <span>Ngày tự ghi phút không tự tạo chuỗi XP.</span>
      </footer>
    </section>
  );
}
