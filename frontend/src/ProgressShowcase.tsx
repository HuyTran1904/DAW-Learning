import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Flame, ShieldCheck, Sparkles, CalendarDays } from "lucide-react";
import { request } from "./http";
import type { Calendar as CalendarData, Lesson, Score } from "./models";

export function RadialGauge({
  value,
  max,
  tone = "cyan",
  label,
}: {
  value: number;
  max: number;
  tone?: "cyan" | "violet" | "mint" | "peach";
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
        const lateClap = hasClap && i === 13; // 0-indexed 13 = step 14
        return { i, hasKick, hasClap, beatHead, lateClap };
      }),
    [score, stepTicks],
  );
  const activeStep = playing ? Math.min(15, Math.floor(position * 16)) : -1;

  return (
    <div className={"heroGroove" + (playing ? " live" : "")} aria-hidden="true">
      <div className="heroGrooveMeta">
        <span>LƯỚI NHỊP 1 Ô · 4/4 · {score.bpm} BPM</span>
        <span className="grooveLegend">
          <i className="dotKick" /> Kick
          <i className="dotClap" /> Clap
        </span>
      </div>
      <div className="heroGrooveCells">
        {cells.map((c) => (
          <div
            key={c.i}
            className={
              "grooveCell" +
              (c.beatHead ? " beatHead" : "") +
              (c.hasKick ? " kick" : "") +
              (c.hasClap ? " clap" : "") +
              (c.lateClap ? " late" : "") +
              (activeStep === c.i ? " active" : "")
            }
          >
            <small>{c.beatHead ? "P" + (c.i / 4 + 1) : c.i + 1}</small>
            <span className="cellBar" />
          </div>
        ))}
        {playing && (
          <div
            className="heroPlayhead"
            style={{ left: `${Math.min(99.5, position * 100)}%` }}
          />
        )}
      </div>
    </div>
  );
}

const WEEK_LABELS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];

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
          const heightPct = mins > 0 ? Math.max(18, Math.round((mins / peak) * 100)) : 8;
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
      { level: string; total: number; practiced: number; confirmed: number; due: number; nextId: string }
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
            <Link
              key={g.level}
              to={"/learn/" + g.nextId}
              className="domainCard"
            >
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
