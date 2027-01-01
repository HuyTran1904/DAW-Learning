import { Link } from "react-router-dom";
import { CalendarDays, Plus } from "lucide-react";

interface ProgressHeaderBarProps {
  doneSteps: number;
  totalLessons: number;
  confirmedCount: number;
  dueCount: number;
  savingMinutes: boolean;
  onOpenCalendar: () => void;
  onAddMinutes: () => void;
}

export function ProgressHeaderBar({
  doneSteps,
  totalLessons,
  confirmedCount,
  dueCount,
  savingMinutes,
  onOpenCalendar,
  onAddMinutes,
}: ProgressHeaderBarProps) {
  return (
    <header className="prSubHeader" aria-label="Tổng quan tiến độ">
      <div className="prSubHeaderLeft">
        <h1 className="prPageTitle">Tiến độ &amp; Nhật ký</h1>
        <span className="prSummaryPill studioMono">
          <span>
            {doneSteps}/{totalLessons} đủ bước
          </span>
          <i className="prPillDot" aria-hidden="true">
            ·
          </i>
          <span>{confirmedCount} minh chứng</span>
          <i className="prPillDot" aria-hidden="true">
            ·
          </i>
          <em className={dueCount > 0 ? "isDue" : ""}>{dueCount} cần ôn</em>
        </span>
      </div>

      <div className="prSubHeaderActions">
        <button
          type="button"
          className="prBtnQuiet"
          title="Mở lịch học & tổng kết tháng [C]"
          onClick={onOpenCalendar}
        >
          <CalendarDays aria-hidden="true" />
          <span>Lịch &amp; tổng kết tháng</span>
        </button>

        <Link className="prBtnQuiet prArrowLink" to="/studio/analyze?history=1">
          <span>Nhật ký bài nộp Coach</span>
          <span className="prArrow" aria-hidden="true">
            →
          </span>
        </Link>

        <button
          type="button"
          className="prBtnChampagne"
          disabled={savingMinutes}
          title="Ghi thêm 15 phút tự luyện hôm nay [G]"
          onClick={onAddMinutes}
        >
          <Plus aria-hidden="true" />
          <span>{savingMinutes ? "Đang ghi…" : "Ghi thêm 15 phút"}</span>
        </button>
      </div>
    </header>
  );
}
