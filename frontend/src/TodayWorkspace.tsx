import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Check,
  ChevronRight,
  Flame,
  Play,
  Sparkles,
} from "lucide-react";
import { inCheck } from "./ClapCheck";
import { nextAction } from "./plan";
import { usePlayer } from "./audio";
import { request } from "./http";
import { Journal } from "./Journey";
import { RadialGauge } from "./ProgressShowcase";
import { TodayHeroCard } from "./TodayHeroCard";
import { TodayAbxConsole } from "./TodayAbxConsole";
import type {
  Calendar as CalendarData,
  Library,
  Result,
  Score,
  Version,
} from "./models";
import "./styles/today-studio.css";

const WEEK_LABELS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];

function ClapReplayBtn({
  score,
  label = "Nghe lại",
}: {
  score: Score;
  label?: string;
}) {
  const { play, playing, deviceError } = usePlayer();
  return (
    <button
      type="button"
      className="recapPlayBtn"
      aria-pressed={!!playing}
      onClick={() => play(score, "Mẫu", false)}
    >
      <Play aria-hidden="true" />
      <span>{deviceError || (playing ? "Dừng mẫu" : label)}</span>
    </button>
  );
}

function TodayBentoRow({
  latest,
  streak,
}: {
  latest?: Result;
  streak: number;
}) {
  const [cal, setCal] = useState<CalendarData>();
  const [ver, setVer] = useState<Version>();

  useEffect(() => {
    let alive = true;
    request<CalendarData>("calendar?day=")
      .then((d) => {
        if (alive) setCal(d);
      })
      .catch(() => {});
    request<Version[]>("versions")
      .then((rows) => {
        if (alive && rows.length) setVer(rows[0]);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);

  const offsetMs = latest ? (latest.score.notes[3].tick - 7200) / 4 : null;
  const lufsMetric = ver?.metrics.find((m) =>
    m.name.toLowerCase().includes("lufs"),
  )?.value;
  const peakMetric = ver?.metrics.find((m) =>
    m.name.toLowerCase().includes("sample peak") ||
    m.name.toLowerCase().includes("interpolated peak") ||
    m.name.toLowerCase().includes("peak"),
  )?.value;
  const corrMetric = ver?.metrics.find((m) =>
    m.name.toLowerCase().includes("phase correlation") ||
    m.name.toLowerCase().includes("correlation"),
  )?.value;
  const hasRealCorr = corrMetric != null && Number.isFinite(corrMetric);
  const corrFillPct = hasRealCorr
    ? Math.round(((Math.max(-1, Math.min(1, corrMetric)) + 1) / 2) * 100)
    : 0;

  const week = cal?.week ?? [];
  const maxMins = Math.max(30, ...week.map((d) => d.actual ?? 0));
  const totalWeekMins = week.reduce((s, x) => s + (x.actual ?? 0), 0);

  return (
    <div className="todayBentoGrid">
      {/* Card 1: AI MixCoach & Audio Measurement (100% Real Bound Telemetry) */}
      <article className="todayBentoCard mixCard">
        <div className="bentoTopHead">
          <small className="bentoEyebrow violet">
            AI MIXCOACH &amp; ĐO ÂM THANH
          </small>
          {ver ? (
            <span className="bentoBadgePill violet studioMono">
              {ver.version}
            </span>
          ) : (
            <Sparkles className="bentoSparkIcon" aria-hidden="true" />
          )}
        </div>
        <h4>
          {latest
            ? latest.passed
              ? "Clap đã khóa đúng phách 4"
              : `Clap đang lệch ${offsetMs} ms`
            : ver
              ? `${ver.project} · ${ver.version}`
              : "Chẩn đoán bản phối & tương thích pha"}
        </h4>
        <p>
          {ver
            ? `Số đo thật từ bản lưu "${ver.project}". Mở Analyzer để đo lại hoặc đối chiếu A/B.`
            : "Tải tệp WAV/FLAC lên Analyzer để đo LUFS, Sample Peak và tương thích pha/mono."}
        </p>

        <div className="bentoMetricBoxes" aria-hidden="true">
          <div className="metricMiniTile">
            <small>LUFS</small>
            <strong
              className={
                (lufsMetric != null ? "cyanVal" : "mutedVal") + " studioMono"
              }
            >
              {lufsMetric != null ? lufsMetric.toFixed(1) : "—"}
            </strong>
          </div>
          <div className="metricMiniTile">
            <small>PEAK</small>
            <strong
              className={
                (peakMetric != null ? "emeraldVal" : "mutedVal") + " studioMono"
              }
            >
              {peakMetric != null ? `${peakMetric.toFixed(1)} dB` : "—"}
            </strong>
          </div>
          <div className="metricMiniTile">
            <small>OFFSET</small>
            <strong
              className={
                (offsetMs != null ? "amberVal" : "mutedVal") + " studioMono"
              }
            >
              {offsetMs == null
                ? "—"
                : offsetMs <= 0
                  ? `${offsetMs} ms`
                  : `+${offsetMs} ms`}
            </strong>
          </div>
        </div>

        <div className="bentoPhaseMeter studioMono" aria-hidden="true">
          <span>-1</span>
          <span className="phaseTrack">
            <i style={{ width: `${corrFillPct}%` }} />
          </span>
          <b className={hasRealCorr ? "emeraldVal" : "mutedVal"}>
            {hasRealCorr
              ? `${corrMetric >= 0 ? "+" : ""}${corrMetric.toFixed(2)}`
              : "Chưa đo"}
          </b>
        </div>

        <Link className="bentoActionLink violet" to="/studio/analyze">
          Phân tích bản của tôi →
        </Link>
      </article>

      {/* Card 2: First Song 10-Stage Journey */}
      <article className="todayBentoCard songCard">
        <div className="bentoTopHead">
          <small className="bentoEyebrow amber">LÀM BÀI NHẠC ĐẦU TIÊN</small>
          <span className="bentoBadgePill amber studioMono">10 chặng</span>
        </div>
        <h4>Từ nhịp trống đến bản xuất đầu tiên</h4>

        <div className="song10SegBar" aria-hidden="true">
          {Array.from({ length: 10 }, (_, idx) => (
            <span key={idx} className={idx < 3 ? "lit" : ""} />
          ))}
        </div>

        <ul className="songStageList" aria-hidden="true">
          <li>
            <span>
              <b className="studioMono amberVal">01</b> · Ý tưởng &amp; Nhịp
              trống
            </span>
            <em className="emeraldVal">Sẵn sàng</em>
          </li>
          <li>
            <span>
              <b className="studioMono">02</b> · Vòng hợp âm &amp; Bassline
            </span>
            <em className="cyanVal">Mẫu A/B</em>
          </li>
          <li>
            <span>
              <b className="studioMono">03</b> · Giai điệu, Mix &amp; Bản xuất
            </span>
            <em>Thực hành</em>
          </li>
        </ul>

        <Link className="bentoActionLink amber" to="/learn/song">
          Mở lộ trình 10 chặng →
        </Link>
      </article>

      {/* Card 3: Weekly Calendar & Activity Temperature */}
      <article className="todayBentoCard weekCard">
        <div className="bentoTopHead">
          <small className="bentoEyebrow cyan">
            LỊCH HỌC &amp; NHIỆT ĐỘ TUẦN
          </small>
          <span className="bentoBadgePill streak studioMono">
            <Flame aria-hidden="true" /> {streak}
          </span>
        </div>

        <div className="weekCapsuleGrid" aria-hidden="true">
          {WEEK_LABELS.map((lbl, idx) => {
            const d = week[idx];
            const mins = d?.actual ?? 0;
            const isToday = cal ? d?.date === cal.today : idx === 2;
            const hPct =
              mins > 0
                ? Math.max(24, Math.round((mins / maxMins) * 100))
                : isToday
                  ? 38
                  : 14;
            return (
              <div
                key={lbl}
                className={
                  "weekCapsuleCol" +
                  (isToday ? " isToday" : "") +
                  (mins > 0 ? " hasMins" : "")
                }
              >
                <div className="capsuleTube">
                  <span style={{ height: `${hPct}%` }} />
                </div>
                <small className="studioMono">{lbl}</small>
              </div>
            );
          })}
        </div>

        <div className="weekTotalRow">
          <span>Quỹ luyện tập trong tuần</span>
          <strong className="studioMono">{totalWeekMins} phút</strong>
        </div>

        <Link className="bentoActionLink cyan" to="/progress/calendar">
          Lịch học ngày và tuần →
        </Link>
      </article>
    </div>
  );
}

export function TodayWorkspace({
  data,
  reload,
}: {
  data: Library;
  reload: () => void;
  clapTitle?: string;
}) {
  const plan = nextAction(data);
  const due = data.lessons.find((l) => l.due);
  const nextLesson = "lesson" in plan ? plan.lesson : undefined;
  const intent = plan.kind === "listen" ? { advance: true } : null;
  const latest = inCheck() ? undefined : data.results[0];
  const previousResult = data.results[1];

  const { clap_today, eq_today } = data.rewards;
  const completed = Number(clap_today) + eq_today;
  const starterLesson =
    due && due.id !== nextLesson?.id
      ? due
      : data.lessons.find((l) => l.id === data.resume) ?? data.lessons[0];

  const launch = (
    <Link className="cta abxPrimaryLink" to={plan.to} state={intent}>
      <span>{plan.label}</span>
      <ArrowRight aria-hidden="true" />
    </Link>
  );

  // 16-step pin positions for Clap strip
  const activeClapScore = latest ? latest.score : data.target;
  const stepTicks = activeClapScore.ppq / 4;
  const prevOffsetMs = previousResult
    ? Math.abs(previousResult.score.notes[3].tick - 7200) / 4
    : 0;
  const curOffsetMs = latest
    ? Math.abs(latest.score.notes[3].tick - 7200) / 4
    : 0;

  return (
    <div className="todayStudioWorkspace">
      {/* 1. Compact 2-Column Hero Card (Above the Fold!) */}
      <TodayHeroCard data={data} />

      {/* 2. Side-by-Side ABX Console + Daily Warmup Checklist (Above / At the Fold!) */}
      <div className="todayConsoleSplit">
        <TodayAbxConsole
          nextLesson={nextLesson}
          eqToday={eq_today}
          launch={launch}
          targetScore={data.target}
        />

        <section className="plan todayWarmupCard">
          <div className="warmupTopHead">
            <RadialGauge
              value={completed}
              max={4}
              tone="gold"
              label={`${completed}/4`}
            />
            <div className="warmupTitleGroup">
              <small className="warmupEyebrow">KHỞI ĐỘNG TAI VÀ NHỊP</small>
              <h2>{completed * 25}% khởi động</h2>
            </div>
            <span className="warmupGoalTag studioMono">Mục tiêu 15p</span>
          </div>

          <div className="warmup4SegBar" aria-hidden="true">
            {Array.from({ length: 4 }, (_, idx) => (
              <span key={idx} className={idx < completed ? "done" : ""} />
            ))}
          </div>
          <progress
            className="srOnly"
            aria-label="Số bước luyện hôm nay"
            value={completed}
            max={4}
          />

          <div className="warmupChecklist">
            <Link
              to="/practice/clap"
              className={"warmupRow" + (clap_today ? " isDone" : "")}
            >
              <span className="rowDot" aria-hidden="true">
                {clap_today ? <Check /> : null}
              </span>
              <span className="rowName">Sửa đúng clap</span>
              <b className="studioMono">{clap_today ? "1/1" : "0/1"}</b>
            </Link>

            <Link
              to="/practice"
              state={{ advance: true }}
              className={"warmupRow" + (eq_today === 3 ? " isDone" : "")}
            >
              <span className="rowDot" aria-hidden="true">
                {eq_today === 3 ? <Check /> : null}
              </span>
              <span className="rowName">Luyện nghe EQ · ABX</span>
              <b className="studioMono amberVal">{eq_today}/3</b>
            </Link>

            {data.rewards.review ? (
              <Link to="/practice/clap" className="warmupRow">
                <span className="rowDot" aria-hidden="true" />
                <span className="rowName">
                  {data.rewards.review_due ? "Đến hạn ôn clap" : "Lịch ôn clap"}{" "}
                  · <span className="studioMono">{data.rewards.review}</span>
                </span>
                <b className="mutedVal">Sắp tới</b>
              </Link>
            ) : (
              <Link to="/practice/clap?mode=listen" className="warmupRow">
                <span className="rowDot" aria-hidden="true" />
                <span className="rowName">Tự kiểm clap bằng tai · 16 bước</span>
                <b className="mutedVal">Sẵn sàng</b>
              </Link>
            )}

            {starterLesson && (
              <Link to={"/learn/" + starterLesson.id} className="warmupRow">
                <span className="rowDot" aria-hidden="true" />
                <span className="rowName">
                  {starterLesson.due ? "Ôn · " : "Bài nền · "}
                  {starterLesson.title}
                </span>
                <b className="cyanVal">Sẵn sàng</b>
              </Link>
            )}
          </div>

          <div className="warmupFooterBar">
            <span className="warmupTimeCluster">
              Tự ghi hôm nay:{" "}
              <strong className="studioMono">{data.today ?? 0} phút</strong>
              <span className="warmupTimeSep" aria-hidden="true">
                ·
              </span>
            </span>
            <Journal data={data} refresh={reload} />
          </div>
        </section>
      </div>

      {/* 3. Single-Row Horizontal 3-Zone Clap 16-Step Strip */}
      <section
        className={"todayClapStrip" + (latest ? " recap" : "")}
        aria-label="Nhịp clap 16 bước"
      >
        <div className="clapLeftCluster">
          <span className={"clapPillBadge" + (latest?.passed ? " ok" : "")}>
            <i aria-hidden="true" />
            {latest
              ? "Clap thứ hai · Lần nộp gần nhất"
              : "Nhịp Clap mẫu · Lưới 16 bước"}
          </span>
          <p className="clapStripSummary">
            {latest ? (
              <>
                <span className="studioMono emeraldVal">
                  Độ lệch {previousResult ? prevOffsetMs : curOffsetMs} ms →{" "}
                  {curOffsetMs} ms
                </span>{" "}
                ·{" "}
                {latest.passed
                  ? "Cả 4 nốt đúng cao độ và trong ±10 ms."
                  : `${latest.message} Đặt tiếng thứ hai vào ô 13.`}
              </>
            ) : (
              <>
                <span className="studioMono">100.0 BPM</span> · Phách 2 (ô 5)
                &amp; Phách 4 (ô 13) · Chuẩn{" "}
                <span className="studioMono">±10 ms</span>
              </>
            )}
          </p>
        </div>

        <div className="clap16Cells" aria-hidden="true">
          {Array.from({ length: 16 }, (_, idx) => {
            const tick = idx * stepTicks;
            const hasClap = activeClapScore.notes.some(
              (n) =>
                n.track === "Clap" && Math.abs(n.tick - tick) < stepTicks / 2,
            );
            const hasKick = activeClapScore.notes.some(
              (n) =>
                n.track === "Kick" && Math.abs(n.tick - tick) < stepTicks / 2,
            );
            const late = hasClap && idx !== 4 && idx !== 12;
            return (
              <span
                key={idx}
                className={
                  "step16Cell" +
                  (hasClap
                    ? late
                      ? " clapLate"
                      : " clapLocked"
                    : hasKick
                      ? " kickBeat"
                      : "")
                }
                title={`Bước ${idx + 1}`}
              />
            );
          })}
        </div>

        <div className="clapStripActions">
          <ClapReplayBtn score={activeClapScore} label="Nghe lại" />
          <Link className="clapResultLink" to="/practice/clap">
            <span>
              {latest
                ? latest.passed
                  ? "Xem kết quả"
                  : "Sửa bài"
                : "Mở bài clap"}
            </span>
            <ChevronRight aria-hidden="true" />
          </Link>
        </div>
      </section>

      {/* 4. Equal-Height 3-Column Bento Grid (No Redundant Bottom Link Rows!) */}
      <TodayBentoRow latest={latest} streak={data.rewards.streak} />
    </div>
  );
}
