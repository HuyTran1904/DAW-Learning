import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Info } from "lucide-react";
import type { Lesson } from "./models";

interface ProgressMasteryCardProps {
  lessons: Lesson[];
  due?: Lesson;
}

export function ProgressMasteryCard({
  lessons,
  due,
}: ProgressMasteryCardProps) {
  const [infoOpen, setInfoOpen] = useState(false);
  const popRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!infoOpen) return;
    const onDown = (e: MouseEvent) => {
      if (!popRef.current?.contains(e.target as Node)) setInfoOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setInfoOpen(false);
    };
    window.addEventListener("mousedown", onDown);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [infoOpen]);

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
      const key = l.level || "Cơ bản";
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

  const dueIndex = useMemo(() => {
    if (!due) return "";
    const idx = lessons.findIndex((l) => l.id === due.id);
    return idx >= 0 ? String(idx + 1).padStart(2, "0") : "";
  }, [lessons, due]);

  return (
    <section
      className="calm-card prMasteryCard"
      aria-label="Bản đồ năng lực 65 kỹ năng"
    >
      <div className="prMasteryHead">
        <div className="prMasteryTitleGroup" ref={popRef}>
          <h2>Bản đồ năng lực {lessons.length} kỹ năng</h2>
          <button
            type="button"
            className={`prInfoBtn${infoOpen ? " isOpen" : ""}`}
            aria-label="Giải thích 3 bước và có minh chứng"
            aria-expanded={infoOpen}
            onClick={() => setInfoOpen((v) => !v)}
          >
            <Info />
          </button>

          {infoOpen && (
            <div
              className="prInfoPopover"
              role="dialog"
              aria-label="Giải thích 3 bước và có minh chứng"
            >
              <strong>Đủ 3 bước vs Có minh chứng</strong>
              <p>
                Hoàn thành đủ 3 bước bài học và nhận XP ghi nhận quá trình luyện
                tập. Một kỹ năng chỉ tính là <b>có minh chứng</b> khi được đối
                chiếu đạt chuẩn qua các phiên bản dự án độc lập.
              </p>
            </div>
          )}
        </div>

        <div className="prMasteryLegend" aria-hidden="true">
          <span>
            <i className="prLegDot isSteps" /> Đủ 3 bước
          </span>
          <span>
            <i className="prLegDot isConfirmed" /> Có minh chứng
          </span>
        </div>
      </div>

      <div className="prTierGrid">
        {groups.map((g) => {
          const stepPct = g.total ? Math.round((g.practiced / g.total) * 100) : 0;
          const confPct = g.total ? Math.round((g.confirmed / g.total) * 100) : 0;
          return (
            <Link
              key={g.level}
              to={`/learn/${g.nextId}`}
              className="calm-subpanel prTierPanel"
            >
              <div className="prTierTop">
                <strong>{g.level}</strong>
                {g.due > 0 ? (
                  <span className="prTierPill isDue studioMono">
                    {g.due} cần ôn
                  </span>
                ) : g.confirmed > 0 ? (
                  <span className="prTierPill isEmerald studioMono">
                    {g.confirmed} minh chứng
                  </span>
                ) : (
                  <span className="prTierPill studioMono">
                    {g.practiced}/{g.total} bài
                  </span>
                )}
              </div>

              <div className="prTierBarTrack" aria-hidden="true">
                <span
                  className="prTierBarSteps"
                  style={{ width: `${Math.max(stepPct, g.due > 0 ? 5 : 0)}%` }}
                />
                {confPct > 0 && (
                  <span
                    className="prTierBarConf"
                    style={{ width: `${confPct}%` }}
                  />
                )}
              </div>

              <div className="prTierFoot studioMono">
                <span>
                  {g.practiced}/{g.total} đủ bước
                </span>
                <span>{g.confirmed} minh chứng</span>
              </div>
            </Link>
          );
        })}
      </div>

      <div className="prMasteryFooter">
        {due ? (
          <>
            <span className="prDueSummary">
              <i className="prDueDot" aria-hidden="true" />
              <span>Đến hạn ôn tiếp theo:</span>
              <strong>
                {dueIndex ? `${dueIndex} · ` : ""}
                {due.title}
              </strong>
            </span>
            <Link
              className="prActionLink prArrowLink isWarm"
              to={`/learn/${due.id}`}
            >
              <span>Ôn ngay</span>
              <span className="prArrow" aria-hidden="true">
                →
              </span>
            </Link>
          </>
        ) : (
          <>
            <span className="prDueSummary">
              <i className="prDueDot isClear" aria-hidden="true" />
              <span>Chưa có kỹ năng đến hạn ôn hôm nay</span>
            </span>
            <Link className="prActionLink prArrowLink isWarm" to="/learn">
              <span>Xem lộ trình</span>
              <span className="prArrow" aria-hidden="true">
                →
              </span>
            </Link>
          </>
        )}
      </div>
    </section>
  );
}
