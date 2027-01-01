import { Link } from "react-router-dom";
import type { Library, Result } from "./models";

interface ProgressKpiRowProps {
  data: Library;
  completed: number;
  todayMinutes: number;
  nextStep: string;
  plan: { to: string; label: string; kind: string };
  intent: { advance: boolean } | null;
  latest?: Result;
}

function SilkyRing({
  value,
  max,
  label,
  tone = "neutral",
}: {
  value: number;
  max: number;
  label: string;
  tone?: "neutral" | "champagne" | "emerald";
}) {
  const pct = max > 0 ? Math.max(0, Math.min(100, (value / max) * 100)) : 0;
  const r = 18;
  const circ = 2 * Math.PI * r;
  const offset = circ * (1 - pct / 100);

  return (
    <div className={`prKpiRing tone-${tone}`} aria-hidden="true">
      <svg viewBox="0 0 44 44">
        <circle className="prRingTrack" cx="22" cy="22" r={r} />
        <circle
          className="prRingFill"
          cx="22"
          cy="22"
          r={r}
          strokeDasharray={circ}
          strokeDashoffset={offset}
          transform="rotate(-90 22 22)"
        />
      </svg>
      <span className="studioMono">{label}</span>
    </div>
  );
}

export function ProgressKpiRow({
  data,
  completed,
  todayMinutes,
  nextStep,
  plan,
  intent,
  latest,
}: ProgressKpiRowProps) {
  const { eq_correct, eq_total, review } = data.rewards;
  const offsetMs = latest
    ? Math.abs(latest.score.notes[3].tick - 7200) / 4
    : null;
  const clapScoreVal =
    offsetMs !== null ? Math.max(0, 150 - offsetMs) : 0;

  return (
    <section
      className="progressCards prKpiRow"
      aria-label="Chỉ số luyện tập hôm nay"
    >
      {/* KPI 1: Khởi động tai & nhịp */}
      <article className="calm-card calm-card-interactive prKpiCard">
        <div className="prKpiHead">
          <div className="prKpiHeadText">
            <span className="prKpiEyebrow">Khởi động tai &amp; nhịp</span>
            <strong className="prKpiValue studioMono">
              {completed}/4 bước ·{" "}
              <em className="isWarm">{todayMinutes}p</em>
            </strong>
          </div>
          <SilkyRing
            value={completed}
            max={4}
            label={`${completed}/4`}
            tone={completed === 4 ? "emerald" : completed > 0 ? "champagne" : "neutral"}
          />
        </div>
        <p className="prKpiDesc">
          {nextStep} 4 bước khởi động mỗi ngày tách biệt 65 bài lộ trình.
        </p>
        <Link className="prActionLink prArrowLink isWarm" to={plan.to} state={intent}>
          <span>{plan.label}</span>
          <span className="prArrow" aria-hidden="true">
            →
          </span>
        </Link>
      </article>

      {/* KPI 2: Phân biệt EQ · ABX */}
      <article className="calm-card calm-card-interactive prKpiCard">
        <div className="prKpiHead">
          <div className="prKpiHeadText">
            <span className="prKpiEyebrow">Phân biệt EQ · ABX</span>
            <strong className="prKpiValue">
              {eq_total ? (
                <span className="studioMono">
                  {eq_correct}/{eq_total} lượt đúng
                </span>
              ) : (
                "Chưa có lượt chấm"
              )}
            </strong>
          </div>
          <SilkyRing
            value={eq_correct}
            max={Math.max(1, eq_total)}
            label={
              eq_total ? `${Math.round((eq_correct / eq_total) * 100)}%` : "—"
            }
            tone={eq_total > 0 ? "champagne" : "neutral"}
          />
        </div>
        <p className="prKpiDesc">
          Từ đầu · Chỉ xét mẫu EQ này.{" "}
          {eq_total
            ? "So độ sáng của tiếng vỗ tay ở giây 0,5."
            : "Phát đủ nguồn A, B và X trước khi chọn đáp án."}
        </p>
        <Link
          className="prActionLink prArrowLink"
          to="/practice"
          state={{ advance: true }}
        >
          <span>Luyện nghe</span>
          <span className="prArrow" aria-hidden="true">
            →
          </span>
        </Link>
      </article>

      {/* KPI 3: Nhịp clap */}
      <article className="calm-card calm-card-interactive prKpiCard">
        <div className="prKpiHead">
          <div className="prKpiHeadText">
            <span className="prKpiEyebrow">Nhịp clap</span>
            <strong className="prKpiValue">
              {offsetMs !== null ? (
                <>
                  Độ lệch ·{" "}
                  <span
                    className={`studioMono${latest?.passed ? " isEmerald" : " isWarm"}`}
                  >
                    {offsetMs} ms
                  </span>
                </>
              ) : (
                "Chưa nộp bài"
              )}
            </strong>
          </div>
          <SilkyRing
            value={clapScoreVal}
            max={150}
            label={offsetMs !== null ? `${offsetMs}ms` : "—"}
            tone={latest?.passed ? "emerald" : offsetMs !== null ? "champagne" : "neutral"}
          />
        </div>
        <p className="prKpiDesc">
          {latest?.passed
            ? "Đạt chuẩn trong bài này, giới hạn ±10 ms."
            : "Đếm bốn phách rồi so trực tiếp với mẫu."}{" "}
          {review ? `Lịch ôn kế tiếp: ${review}.` : ""}
        </p>
        <Link className="prActionLink prArrowLink" to="/practice/clap">
          <span>{latest?.passed ? "Mở lại bài" : "Sửa nhịp"}</span>
          <span className="prArrow" aria-hidden="true">
            →
          </span>
        </Link>
      </article>
    </section>
  );
}
