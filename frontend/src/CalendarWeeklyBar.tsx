import { Download, Plus } from "lucide-react";
import type { Measure } from "./models";

export type WeekBarPoint = {
  monday: string;
  label: string;
  recorded: number;
  target: number;
  isCurrent: boolean;
};

export function CalendarWeeklyBar({
  day,
  today,
  weekMinutes,
  targetMinutes,
  goal,
  measures,
  summaryOpen,
  weekHistory,
  historyLoading,
  busy,
  onQuickLog15,
}: {
  day: string;
  today: string;
  weekMinutes: number;
  targetMinutes: number;
  goal: string;
  measures: Measure[];
  summaryOpen: boolean;
  weekHistory: WeekBarPoint[];
  historyLoading: boolean;
  busy: boolean;
  onQuickLog15: () => void;
}) {
  const safeTarget = Math.max(1, targetMinutes || 105);
  const pct =
    targetMinutes > 0
      ? Math.min(100, Math.round((weekMinutes / safeTarget) * 100))
      : 0;
  const maxBarMinutes = Math.max(
    safeTarget,
    ...weekHistory.map((item) => Math.max(item.recorded, item.target)),
    30,
  );
  const canLogToday = day <= today;

  return (
    <section
      className={"calWeeklyCard calmCard" + (summaryOpen ? " isExpanded" : "")}
      aria-label="Tổng kết tuần hiện tại"
    >
      <div className="calWeeklyRow">
        <div className="calWeeklyMetric">
          <span className="calWeeklyKicker">Tuần hiện tại</span>
          <strong className="calWeeklyBigValue">
            <span className="calWeeklyPrefix">Tuần này · </span>
            {weekMinutes} phút
          </strong>
        </div>

        <div className="calWeeklyProgressCol">
          <div className="calWeeklyProgressMeta">
            <span className="calWeeklyGoalRatio">
              Mục tiêu tuần này · <strong>{weekMinutes}/{targetMinutes}</strong> phút
            </span>
            {goal && <span className="calWeeklyGoalChip">{goal}</span>}
          </div>
          <div className="calWeeklyTrack" aria-hidden="true">
            <div
              className={"calWeeklyFill" + (pct >= 100 ? " isPass" : "")}
              style={{ width: `${pct}%` }}
            />
          </div>
        </div>

        <div className="calWeeklyActions">
          <span className="calWeeklyPct">{pct}%</span>
          <a
            className="calCsvLink"
            download="weeks.csv"
            href={"/api/v1/calendar/csv?day=" + encodeURIComponent(day)}
            title="Tải tệp CSV tổng kết 8 tuần"
          >
            <Download size={13} aria-hidden="true" />
            <span>Tải tổng kết 8 tuần</span>
          </a>
          <button
            type="button"
            className="calPrimaryCta"
            disabled={busy || !canLogToday}
            onClick={onQuickLog15}
            title={
              canLogToday
                ? "Cộng thêm 15 phút tự luyện cho ngày đang chọn"
                : "Chỉ ghi phút cho hôm nay hoặc ngày trước đó"
            }
          >
            <Plus size={14} aria-hidden="true" />
            <span>Ghi 15 phút</span>
          </button>
        </div>
      </div>

      <div
        className={"calSummaryDrawer" + (summaryOpen ? " isOpen" : "")}
        aria-hidden={!summaryOpen}
      >
        <div className="calSummaryDrawerInner">
          <div className="calSummaryDivider" />
          <div className="calSummaryBody">
            <div className="calChartPane">
              <div className="calSummarySubHead">
                <span className="calSummaryLabel">Biểu đồ 8 tuần gần nhất</span>
                <span className="calSummaryMeta">
                  Nguồn: nhật ký tự ghi (phút / mục tiêu tuần)
                </span>
              </div>

              {historyLoading && weekHistory.length === 0 ? (
                <p className="calSummaryEmpty">Đang tải dữ liệu 8 tuần…</p>
              ) : weekHistory.length === 0 ? (
                <p className="calSummaryEmpty">
                  Chưa có dữ liệu 8 tuần cho mốc này.
                </p>
              ) : (
                <div className="calBarsGrid" role="list" aria-label="8 tuần gần nhất">
                  {weekHistory.map((item) => {
                    const hPct =
                      item.recorded > 0
                        ? Math.max(
                            10,
                            Math.round((item.recorded / maxBarMinutes) * 100),
                          )
                        : 4;
                    const hitTarget =
                      item.target > 0 && item.recorded >= item.target;
                    return (
                      <div
                        key={item.monday}
                        role="listitem"
                        className={
                          "calBarCol" + (item.isCurrent ? " isCurrent" : "")
                        }
                        title={`Tuần ${item.monday}: ${item.recorded}/${item.target} phút`}
                      >
                        <span className="calBarVal">
                          {item.recorded > 0 ? `${item.recorded}p` : "0"}
                        </span>
                        <span className="calBarTrack">
                          <span
                            className={[
                              "calBarFill",
                              hitTarget ? "isPass" : "",
                              item.isCurrent ? "isCurrent" : "",
                              item.recorded === 0 ? "isEmpty" : "",
                            ]
                              .filter(Boolean)
                              .join(" ")}
                            style={{ height: `${hPct}%` }}
                          />
                        </span>
                        <span className="calBarLabel">{item.label}</span>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="calMeasuresPane">
              <div className="calSummarySubHead">
                <span className="calSummaryLabel">Tiến độ 5 hạng mục</span>
                <span className="calSummaryMeta">Trong tuần đang chọn</span>
              </div>
              <div className="calMeasuresList">
                {measures.length === 0 ? (
                  <p className="calMeasuresEmpty">
                    Chưa đặt mục tiêu theo tuần — bạn có thể thiết lập số phút
                    &amp; số ngày học ở bảng bên phải.
                  </p>
                ) : (
                  measures.map((m) => {
                    const done = m.target > 0 && m.recorded >= m.target;
                    return (
                      <div
                        key={m.label}
                        className={"calMeasureRow" + (done ? " isDone" : "")}
                      >
                        <span className="calMeasureName">{m.label}</span>
                        <span className="calMeasureVals">
                          <strong>
                            {m.recorded} / {m.target}
                          </strong>
                          <small>Còn {m.available}</small>
                        </span>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
