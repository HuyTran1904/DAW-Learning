import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Flame, ShieldCheck, Sparkles, CalendarDays } from "lucide-react";
import { request } from "./http";
import type { Calendar as CalendarData, Lesson, Result, Score, Version } from "./models";

export function RadialGauge({
  value,
  max,
  tone = "gold",
  label,
}: {
  value: number;
  max: number;
  tone?: "gold" | "cyan" | "violet" | "mint" | "peach";
  label: string;
}) {
  const pct = max > 0 ? Math.max(0, Math.min(100, (value / max) * 100)) : 0;
  return (
    <div className={"radialGauge " + tone} aria-hidden="true">
      <svg viewBox="0 0 56 56">
        <circle className="gaugeTrack" cx="28" cy="28" r="22" />
        <circle
          className="gaugeArc"
          cx="28"
          cy="28"
          r="22"
          pathLength={100}
          strokeDasharray={`${pct} 100`}
          transform="rotate(-90 28 28)"
        />
      </svg>
      <span>{label}</span>
    </div>
  );
}

// Minimalist 16-Step Hairline Transient Pin Visualizer (Matches Image 1 Hero)
export function HeroGrooveStrip({
  score,
  playing,
  position,
}: {
  score: Score;
  playing: boolean;
  position: number;
}) {
  const stepTicks = score.ppq / 4;
  const cells = useMemo(
    () =>
      Array.from({ length: 16 }, (_, i) => {
        const tick = i * stepTicks;
        const hasKick = score.notes.some(
          (n) => n.track === "Kick" && Math.abs(n.tick - tick) < stepTicks / 2,
        );
        const hasClap = score.notes.some(
          (n) => n.track === "Clap" && Math.abs(n.tick - tick) < stepTicks / 2,
        );
        const beatHead = i % 4 === 0;
        const lateClap = hasClap && i === 13;
        const heightPct = hasClap
          ? 88
          : hasKick
            ? 74
            : beatHead
              ? 44
              : i % 2 === 0
                ? 30
                : 20;
        return { i, hasKick, hasClap, beatHead, lateClap, heightPct };
      }),
    [score, stepTicks],
  );
  const activeStep = playing ? Math.min(15, Math.floor(position * 16)) : -1;

  return (
    <div className={"atelierPinBox" + (playing ? " live" : "")} aria-hidden="true">
      <div className="atelierPinBeats">
        <span>P1</span>
        <span>P2</span>
        <span>P3</span>
        <span>P4</span>
      </div>
      <div className="atelierPinStage">
        {cells.map((c) => {
          const hit = c.hasKick || c.hasClap;
          return (
            <div
              key={c.i}
              className={
                "pinCol" +
                (hit ? " hit" : "") +
                (c.lateClap ? " late" : "") +
                (activeStep === c.i ? " active" : "")
              }
            >
              <div className="pinTrack">
                <span
                  className="pinStem"
                  style={{ height: `${c.heightPct}%` }}
                >
                  {(hit || activeStep === c.i) && <i className="pinTip" />}
                </span>
              </div>
              <small>{c.i + 1}</small>
            </div>
          );
        })}
        {playing && (
          <div
            className="atelierLaserHead"
            style={{ left: `${Math.min(99.2, position * 100)}%` }}
          />
        )}
      </div>
    </div>
  );
}

const WEEK_LABELS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];

// Bottom 3-Column Bento Grid for /today (Matches Image 1 Bottom Cards)
export function AtelierLoungeBento({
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

  const offsetMs = latest
    ? Math.abs(latest.score.notes[3].tick - 7200) / 4
    : 150;
  const lufsMetric = ver?.metrics.find((m) =>
    m.name.toLowerCase().includes("lufs"),
  )?.value;
  const peakMetric = ver?.metrics.find((m) =>
    m.name.toLowerCase().includes("peak"),
  )?.value;

  const week = cal?.week ?? [];
  const maxMins = Math.max(30, ...week.map((d) => d.actual ?? 0));

  return (
    <div className="atelierBento3">
      {/* Card 1: AI MixCoach & Audio Measurement */}
      <div className="bentoCard">
        <div className="bentoHead">
          <small>AI MIXCOACH &amp; ĐO ÂM THANH</small>
          <Sparkles aria-hidden="true" />
        </div>
        <h4>
          {latest
            ? latest.passed
              ? "Clap đã khóa đúng phách 4"
              : `Clap đang lệch ${offsetMs} ms`
            : ver
              ? `${ver.project} · ${ver.version}`
              : "Chẩn đoán bản phối & hỏi FL Studio"}
        </h4>
        <p>
          {latest
            ? "Đối chiếu transient trên lưới 16 bước và kiểm tra tương thích pha/mono cùng cố vấn âm học."
            : "Đo LUFS, Sample Peak, phổ Welch 5 vùng và nhận hướng dẫn từng phím tắt trong FL Studio."}
        </p>
        <div className="bentoStats3" aria-hidden="true">
          <div>
            <small>LUFS</small>
            <strong className="emeraldText">
              {lufsMetric != null ? lufsMetric.toFixed(1) : "−14.0"}
            </strong>
          </div>
          <div>
            <small>PEAK</small>
            <strong className="emeraldText">
              {peakMetric != null ? peakMetric.toFixed(1) : "−1.0"}
            </strong>
          </div>
          <div>
            <small>OFFSET</small>
            <strong className="goldText">
              {offsetMs === 0 ? "0 ms" : `+${offsetMs} ms`}
            </strong>
          </div>
        </div>
        <Link className="bentoGoldLink" to="/studio/analyze">
          Phân tích bản của tôi →
        </Link>
      </div>

      {/* Card 2: First Song 10-Stage Journey */}
      <div className="bentoCard">
        <div className="bentoHead">
          <small>LÀM BÀI NHẠC ĐẦU TIÊN</small>
          <span className="bentoPill">10 chặng</span>
        </div>
        <h4>Từ nhịp trống đến bản xuất đầu tiên</h4>
        <div className="bentoSegments" aria-hidden="true">
          <span className="done" />
          <span className="done" />
          <span className="done" />
          <span />
          <span />
        </div>
        <ul className="bentoStageList" aria-hidden="true">
          <li>
            <span>01 · Ý tưởng &amp; Nhịp trống</span>
            <em className="goldText">Sẵn sàng</em>
          </li>
          <li>
            <span>02 · Vòng hợp âm &amp; Bassline</span>
            <em className="goldText">Mẫu A/B</em>
          </li>
          <li>
            <span>03 · Giai điệu, Mix &amp; Bản xuất</span>
            <em>Thực hành</em>
          </li>
        </ul>
        <Link className="bentoGoldLink" to="/learn/song">
          Mở lộ trình 10 chặng →
        </Link>
      </div>

      {/* Card 3: Weekly Calendar & Activity Temperature */}
      <div className="bentoCard">
        <div className="bentoHead">
          <small>LỊCH HỌC &amp; NHIỆT ĐỘ TUẦN</small>
          <span className="bentoStreak">
            <Flame aria-hidden="true" /> {streak}
          </span>
        </div>
        <div className="bentoWeekBars" aria-hidden="true">
          {WEEK_LABELS.map((lbl, idx) => {
            const d = week[idx];
            const mins = d?.actual ?? 0;
            const isToday = cal ? d?.date === cal.today : idx === 5;
            const hPct =
              mins > 0
                ? Math.max(22, Math.round((mins / maxMins) * 100))
                : isToday
                  ? 34
                  : 18;
            return (
              <div
                key={lbl}
                className={
                  "bentoDayCol" + (isToday || mins > 0 ? " highlight" : "")
                }
              >
                <div className="bentoDayTrack">
                  <span style={{ height: `${hPct}%` }} />
                </div>
                <small>{lbl}</small>
              </div>
            );
          })}
        </div>
        <div className="bentoMetaRow">
          <span>Quỹ luyện tập trong tuần</span>
          <strong>
            {week.reduce((s, x) => s + (x.actual ?? 0), 0)} phút
          </strong>
        </div>
        <Link className="bentoGoldLink" to="/progress/calendar">
          Lịch học ngày và tuần →
        </Link>
      </div>
    </div>
  );
}

export function WeeklyHeatStrip() {
  const [cal, setCal] = useState<CalendarData>();
  useEffect(() => {
    let mounted = true;
    request<CalendarData>("calendar?day=")
      .then((d) => {
        if (mounted) setCal(d);
      })
      .catch(() => {});
    return () => {
      mounted = false;
    };
  }, []);

  if (!cal) return null;
  const totalMinutes = cal.week.reduce((acc, d) => acc + (d.actual ?? 0), 0);
  const peak = Math.max(45, ...cal.week.map((d) => d.actual ?? 0));

  return (
    <section className="weeklyHeatCard" aria-label="Nhiệt độ luyện tập trong tuần">
      <div className="heatHeader">
        <div>
          <b>NHỊP ĐỘ TUẦN NÀY</b>
          <h3>
            <Flame aria-hidden="true" /> {totalMinutes} phút đã ghi nhận
          </h3>
        </div>
        <Link to="/progress/calendar" className="heatLink">
          <CalendarDays aria-hidden="true" /> Mở lịch chi tiết →
        </Link>
      </div>
      <div className="weekBars" aria-hidden="true">
        {cal.week.map((d, idx) => {
          const mins = d.actual ?? 0;
          const heightPct =
            mins > 0 ? Math.max(18, Math.round((mins / peak) * 100)) : 10;
          const isToday = d.date === cal.today;
          return (
            <div
              key={d.date}
              className={
                "weekCol" +
                (isToday ? " today" : "") +
                (mins > 0 ? " active" : "")
              }
            >
              <small className="weekMins">{mins > 0 ? `${mins}p` : "–"}</small>
              <div className="weekBarTrack">
                <div className="weekBarFill" style={{ height: `${heightPct}%` }} />
              </div>
              <span className="weekDay">{WEEK_LABELS[idx] ?? d.date.slice(-2)}</span>
            </div>
          );
        })}
      </div>
    </section>
  );
}

export function DomainMasteryGrid({ lessons }: { lessons: Lesson[] }) {
  const groups = useMemo(() => {
    const map = new Map<
      string,
      {
        level: string;
        total: number;
        practiced: number;
        confirmed: number;
        due: number;
        nextId: string;
      }
    >();
    for (const l of lessons) {
      const key = l.level || "Kỹ năng cốt lõi";
      const cur = map.get(key) ?? {
        level: key,
        total: 0,
        practiced: 0,
        confirmed: 0,
        due: 0,
        nextId: l.id,
      };
      cur.total += 1;
      if (l.steps === 3) cur.practiced += 1;
      else if (cur.practiced === cur.total - 1) cur.nextId = l.id;
      if (l.confirmed) cur.confirmed += 1;
      if (l.due) cur.due += 1;
      map.set(key, cur);
    }
    return Array.from(map.values());
  }, [lessons]);

  return (
    <section className="domainMatrix" aria-label="Phân bổ kỹ năng theo cấp độ">
      <div className="domainMatrixHead">
        <div>
          <b>BẢN ĐỒ NĂNG LỰC ĐA TẦNG</b>
          <h3>Thực hành bước học vs Minh chứng độc lập</h3>
        </div>
        <div className="domainLegend" aria-hidden="true">
          <span>
            <i className="legSteps" /> Đủ 3 bước
          </span>
          <span>
            <i className="legConfirmed" /> Có minh chứng
          </span>
        </div>
      </div>
      <p className="pedagogyNote">
        <ShieldCheck aria-hidden="true" />
        <span>
          Hoàn thành 3 bước và nhận XP ghi nhận quá trình luyện tập; một kỹ năng
          chỉ tính là <b>có minh chứng</b> khi được đối chiếu qua các phiên bản
          dự án độc lập.
        </span>
      </p>
      <div className="domainCards">
        {groups.map((g) => {
          const stepPct = g.total ? Math.round((g.practiced / g.total) * 100) : 0;
          const confPct = g.total ? Math.round((g.confirmed / g.total) * 100) : 0;
          return (
            <Link key={g.level} to={"/learn/" + g.nextId} className="domainCard">
              <div className="domainTop">
                <strong>{g.level}</strong>
                {g.due > 0 ? (
                  <span className="domainBadge due">{g.due} cần ôn</span>
                ) : g.confirmed > 0 ? (
                  <span className="domainBadge mint">
                    <Sparkles aria-hidden="true" /> {g.confirmed} minh chứng
                  </span>
                ) : (
                  <span className="domainBadge">
                    {g.practiced}/{g.total} bài
                  </span>
                )}
              </div>
              <div className="dualBar" aria-hidden="true">
                <div className="dualSteps" style={{ width: `${stepPct}%` }} />
                <div className="dualConfirmed" style={{ width: `${confPct}%` }} />
              </div>
              <small>
                {g.practiced}/{g.total} đủ bước · {g.confirmed} minh chứng
              </small>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
