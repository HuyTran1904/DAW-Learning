import { Link } from "react-router-dom";
import type { PracticeTabId } from "./PracticeModeBar";

export type MentorSnapshot = {
  badge: string;
  actionLabel: string;
  onAction: () => void;
  advice: string;
  stats: readonly [string, string][];
};

export type PracticeQuestItem = {
  id: string;
  label: string;
  progress: string;
  done: boolean;
  onClick?: () => void;
  to?: string;
};

export function PracticeMentorDock({
  activeTab,
  mentor,
  asking,
  onToggleAsk,
  accuracyPct,
  correctCount,
  totalCount,
  achievementsCount,
  recentHistory,
  quests,
}: {
  activeTab: PracticeTabId;
  mentor: MentorSnapshot;
  asking: boolean;
  onToggleAsk: () => void;
  accuracyPct: number;
  correctCount: number;
  totalCount: number;
  achievementsCount: number;
  recentHistory: { round: number; answer: string; outcome: "ok" | "miss" | "study" }[];
  quests: PracticeQuestItem[];
}) {
  const filledSegs = totalCount
    ? Math.max(1, Math.min(5, Math.round((accuracyPct / 100) * 5)))
    : 0;

  return (
    <aside className="calmPracticeDock" aria-label="Trợ lý và tiến độ phiên tập">
      {/* 1. AI Mentor Card (Dynamic per tab, zero dead black space) */}
      <section className="coach calmDockCard" key={"mentor-" + activeTab}>
        <div className="calmDockHead">
          <h2>AI Mentor</h2>
          <button
            type="button"
            className="askEar calmDockTextAction"
            aria-expanded={asking}
            onClick={onToggleAsk}
          >
            Hỏi về bài này
          </button>
        </div>

        <div className="calmMentorTopRow">
          <span className="calmMentorPill">{mentor.badge}</span>
          <button
            type="button"
            className="calmMentorQuickBtn"
            onClick={mentor.onAction}
          >
            {mentor.actionLabel}
          </button>
        </div>

        <p className="calmMentorAdvice">{mentor.advice}</p>

        <div className="calmMentorStatsRow">
          {mentor.stats.map(([label, val]) => (
            <div key={label} className="calmMentorStatCell">
              <span>{label}</span>
              <strong className="studioMono">{val}</strong>
            </div>
          ))}
        </div>
      </section>

      {/* 2. Session Accuracy Card */}
      <section className="master calmDockCard">
        <div className="calmAccuracyHead">
          <div>
            <h2>Độ chuẩn phiên này</h2>
            <small>Phòng tập · Đang chấm trực tiếp</small>
          </div>
          <strong className="calmAccuracyPct studioMono">{accuracyPct}%</strong>
        </div>

        <div className="calmAccuracyTrack" aria-hidden="true">
          <span
            className="calmAccuracyFill"
            style={{ width: `${accuracyPct}%` }}
          />
        </div>
        <div className="calmAccuracySegs" aria-hidden="true">
          {[0, 1, 2, 3, 4].map((idx) => (
            <span
              key={idx}
              className={idx < filledSegs ? "isLit" : ""}
            />
          ))}
        </div>
        <progress
          className="srOnlyProgress"
          aria-label="Lượt đúng trên tổng lượt EQ"
          value={correctCount}
          max={totalCount || 1}
        />

        <div className="calmAccuracyFoot">
          <p>
            {totalCount
              ? `${correctCount}/${totalCount} lượt đúng`
              : "Chưa có lượt chấm"}
          </p>
          <Link to="/progress">
            {achievementsCount || 3} huy hiệu →
          </Link>
        </div>

        {recentHistory.length > 0 && (
          <div className="calmRecentStrip" aria-label="5 lượt tập gần nhất">
            {recentHistory.slice(0, 4).map((item) => (
              <div key={item.round} className="calmRecentItem">
                <span className="studioMono">
                  #{item.round} · X={item.answer}
                </span>
                <span
                  className={
                    item.outcome === "ok"
                      ? "isOk"
                      : item.outcome === "miss"
                        ? "isMiss"
                        : ""
                  }
                >
                  {item.outcome === "ok"
                    ? "Đúng"
                    : item.outcome === "miss"
                      ? "Chưa đúng"
                      : "Tự học"}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* 3. Session Quests Card (Minimal Hairline List) */}
      <section className="quests calmDockCard" aria-live="polite">
        <div className="calmDockHead">
          <h2>Nhiệm vụ phiên này</h2>
        </div>

        <div className="calmQuestList">
          {quests.map((q) => {
            const inner = (
              <>
                <span
                  className={"calmQuestCircle" + (q.done ? " isDone" : "")}
                  aria-hidden="true"
                >
                  {q.done ? "✓" : ""}
                </span>
                <span className="calmQuestTitle">{q.label}</span>
                <b className="calmQuestProg studioMono">{q.progress}</b>
              </>
            );
            if (q.to) {
              return (
                <Link
                  key={q.id}
                  to={q.to}
                  className={"calmQuestRow" + (q.done ? " isDone" : "")}
                >
                  {inner}
                </Link>
              );
            }
            return (
              <button
                key={q.id}
                type="button"
                className={"calmQuestRow" + (q.done ? " isDone" : "")}
                onClick={q.onClick}
              >
                {inner}
              </button>
            );
          })}
        </div>
      </section>
    </aside>
  );
}
