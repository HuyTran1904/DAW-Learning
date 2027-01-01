import { Link } from "react-router-dom";
import { AlertCircle, ArrowRight, CheckCircle2 } from "lucide-react";
import type { Lesson, Result, Score } from "./models";

interface ClapResultDockProps {
  draftStep: number;
  current: number;
  score: Score;
  result?: Result;
  previous?: Result;
  lessons: Lesson[];
  earCheck: boolean;
  busy: boolean;
  onEditAgain: () => void;
}

export function ClapResultDock({
  draftStep,
  current,
  score,
  result,
  previous,
  lessons,
  earCheck,
  busy,
  onEditAgain,
}: ClapResultDockProps) {
  const isSubmitted = draftStep === 4 && Boolean(result);
  const isPassed = Boolean(isSubmitted && result?.passed);
  const msPerStep = Math.round(15000 / (score.bpm || 100));
  const currentOffsetMs = Math.abs(current - 12) * msPerStep;
  const prevOffsetMs = previous
    ? Math.abs((previous.score.notes[3]?.tick ?? 7200) - 7200) / 4
    : currentOffsetMs;
  const currentAbsMs = Math.abs((score.notes[3]?.tick ?? 7200) - 7200) / 4;
  const nextLessonPath = lessons.some((l) => l.id === "groove")
    ? "/learn/groove"
    : "/learn";

  if (isPassed && result) {
    return (
      <section
        className="silky-card-pass clpResultCard clapFeedback"
        aria-live="polite"
        tabIndex={-1}
      >
        <div className="clpResultHead">
          <div className="clpResultTitleWrap">
            <CheckCircle2 className="clpPassIcon" aria-hidden="true" />
            <h2>Đạt mục tiêu bài này</h2>
          </div>
          <span className="clpResultPill studioMono">
            {result.xp ? `+${result.xp} XP` : result.practiced ? "Đã luyện" : "Đã đạt"}
          </span>
        </div>

        <p className="clpResultMsg">{result.message}</p>

        <div className="clpMetricPair">
          <div className="calm-subpanel clpMetricTile">
            <span className="clpMetricLbl">Độ lệch đã sửa</span>
            <strong className="clpMetricVal isPass studioMono">
              {prevOffsetMs} ms → {currentAbsMs} ms
            </strong>
          </div>
          <div className="calm-subpanel clpMetricTile">
            <span className="clpMetricLbl">Ngưỡng chuẩn</span>
            <strong className="clpMetricVal studioMono">
              ±10 ms · Lưới thẳng
            </strong>
          </div>
        </div>

        <p className="clpResultFootNote">
          Chỉ xét lưới thẳng của bài này (±10 ms), không đánh giá swing.
          {previous ? ` Lần trước: ${previous.message}` : ""}
        </p>

        <Link className="cta clpNextLessonBtn" to={nextLessonPath}>
          <span>Học bài tiếp theo</span>
          <ArrowRight aria-hidden="true" />
        </Link>
      </section>
    );
  }

  const direction =
    current > 12 ? "sang trái (←)" : current < 12 ? "sang phải (→)" : "giữ nguyên";

  return (
    <section
      className="silky-card-warn clpResultCard clapFeedback"
      aria-live="polite"
      tabIndex={-1}
    >
      <div className="clpResultHead">
        <div className="clpResultTitleWrap">
          <AlertCircle className="clpWarnIcon" aria-hidden="true" />
          <h2>
            {isSubmitted && result
              ? "Cần thử lại"
              : earCheck
                ? "Đang tự kiểm bằng tai"
                : current === 12
                  ? "Sẵn sàng chấm nhịp"
                  : "Clap 2 đang lệch phách 4"}
          </h2>
        </div>
        <span className="clpResultPill isWarn studioMono">
          {earCheck
            ? "Ẩn ms"
            : current === 12
              ? "0 ms"
              : `${current > 12 ? "+" : "-"}${currentOffsetMs} ms`}
        </span>
      </div>

      <p className="clpResultMsg">
        {isSubmitted && result
          ? result.message
          : earCheck
            ? "Nghe mẫu chuẩn [M] rồi nghe Bản của tôi [Space], dịch Clap 2 bằng phím ← → tới khi hai tiếng khớp phách 4."
            : current === 12
              ? "Clap 2 đã nằm ngay Ô 13 (Phách 4). Bấm nút chấm nhịp ở chân lưới để chấm điểm và lưu tiến độ."
              : `Hãy dịch Clap 2 ${direction} về ô đầu Phách 4 (Ô 13) rồi nghe lại Bản của tôi.`}
      </p>

      <div className="clpMetricPair">
        <div className="calm-subpanel clpMetricTile">
          <span className="clpMetricLbl">Độ lệch hiện tại</span>
          <strong className="clpMetricVal isWarn studioMono">
            {earCheck ? `Ô ${current + 1}` : `Ô ${current + 1} · ${currentOffsetMs} ms`}
          </strong>
        </div>
        <div className="calm-subpanel clpMetricTile">
          <span className="clpMetricLbl">Ngưỡng chuẩn</span>
          <strong className="clpMetricVal studioMono">
            ±10 ms · Lưới thẳng
          </strong>
        </div>
      </div>

      {isSubmitted && result && !result.passed ? (
        <button
          type="button"
          className="cta clpNextLessonBtn"
          disabled={busy}
          onClick={onEditAgain}
        >
          <span>Sửa và nghe lại</span>
        </button>
      ) : (
        <p className="clpResultFootNote">
          Mẹo: Bật công tắc Đếm phách 1–4 để nghe tiếng click dẫn nhịp rõ hơn
          khi so sánh với mẫu chuẩn.
        </p>
      )}
    </section>
  );
}
