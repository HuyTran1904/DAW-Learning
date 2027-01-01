import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ChevronRight, Info, Piano, Play, Square } from "lucide-react";
import { usePlayer } from "./audio";
import type { Result, Summary } from "./models";

export type ProgressLogTab = "clap" | "xp";

interface ProgressLogDockProps {
  rewards: Summary;
  results: Result[];
  activeTab: ProgressLogTab;
  onChangeTab: (tab: ProgressLogTab) => void;
}

function formatSavedTime(iso: string): string {
  try {
    const dt = new Date(iso);
    const time = dt.toLocaleTimeString("vi-VN", {
      timeZone: "Asia/Ho_Chi_Minh",
      hour12: false,
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
    const date = dt.toLocaleDateString("vi-VN", {
      timeZone: "Asia/Ho_Chi_Minh",
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
    });
    return `${time} · ${date}`;
  } catch {
    return iso;
  }
}

function awardSubline(reason: string): string {
  const low = reason.toLowerCase();
  if (low.includes("đạt mục tiêu")) return "Bài Căn nhịp tiếng vỗ tay (±10 ms)";
  if (low.includes("thực hành")) return "Nộp bài luyện nhịp trên bàn DAW";
  if (low.includes("ôn")) return "Hoàn thành kỳ ôn đến hạn";
  return "Ghi nhận từ thực hành có kiểm tra";
}

export function ProgressLogDock({
  rewards,
  results,
  activeTab,
  onChangeTab,
}: ProgressLogDockProps) {
  const player = usePlayer();
  const [xpInfoOpen, setXpInfoOpen] = useState(false);
  const [expandedId, setExpandedId] = useState<string>(
    () => results[0]?.attempt_id ?? "",
  );
  const autoOpenedRef = useRef<boolean>(Boolean(results[0]));
  const xpPopRef = useRef<HTMLDivElement>(null);
  const tabsWrapRef = useRef<HTMLDivElement>(null);
  const [sliderStyle, setSliderStyle] = useState<{ left: number; width: number }>(
    { left: 3, width: 160 },
  );

  // Auto-expand newest result once when list transitions from empty -> populated
  useEffect(() => {
    if (!autoOpenedRef.current && results[0]) {
      autoOpenedRef.current = true;
      setExpandedId(results[0].attempt_id);
    }
  }, [results]);

  useEffect(() => {
    if (!xpInfoOpen) return;
    const onDown = (e: MouseEvent) => {
      if (!xpPopRef.current?.contains(e.target as Node)) setXpInfoOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setXpInfoOpen(false);
    };
    window.addEventListener("mousedown", onDown);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [xpInfoOpen]);

  useLayoutEffect(() => {
    const updateSlider = () => {
      const wrap = tabsWrapRef.current;
      if (!wrap) return;
      const btn = wrap.querySelector<HTMLButtonElement>(
        `button[data-tab="${activeTab}"]`,
      );
      if (btn) {
        setSliderStyle({ left: btn.offsetLeft, width: btn.offsetWidth });
      }
    };
    updateSlider();
    window.addEventListener("resize", updateSlider);
    return () => window.removeEventListener("resize", updateSlider);
  }, [activeTab, results.length, rewards.awards.length]);

  return (
    <aside className="prRightDock" aria-label="Thực hành và nhật ký">
      {/* Top Warm XP Summary Card */}
      <section className="calm-card calm-card-warm prXpCard">
        <div className="prXpTopRow">
          <div className="prXpEyebrowGroup" ref={xpPopRef}>
            <span className="prCardEyebrow">Thực hành có kiểm tra</span>
            <button
              type="button"
              className={`prInfoBtn${xpInfoOpen ? " isOpen" : ""}`}
              aria-label="Giải thích cách tính giờ Việt Nam và điểm XP"
              aria-expanded={xpInfoOpen}
              onClick={() => setXpInfoOpen((v) => !v)}
            >
              <Info />
            </button>

            {xpInfoOpen && (
              <div
                className="prInfoPopover isAlignRight"
                role="dialog"
                aria-label="Quy tắc tính ngày và XP"
              >
                <strong>Giờ Việt Nam &amp; mốc +5 XP</strong>
                <p>
                  Chỉnh nốt rồi nộp để tính ngày theo múi giờ Việt Nam (UTC+7).
                  Ghi phút riêng không cộng XP và XP không xác nhận thành thạo.
                </p>
                <p>
                  +5 XP mỗi mốc: lần đầu thực hành, lần đầu đạt mục tiêu và mỗi
                  kỳ ôn đến hạn làm đúng.
                </p>
              </div>
            )}
          </div>

          <div className="prXpDayStats">
            <span className="studioMono">{rewards.days} ngày thực hành</span>
            <small className="studioMono">Kỷ lục {rewards.best} ngày</small>
          </div>
        </div>

        <div className="prXpHeroLine">
          <strong className="prXpTotal studioMono">{rewards.total} XP</strong>
          <i className="prPillDot" aria-hidden="true">
            ·
          </i>
          <span className="prXpStreak">Chuỗi {rewards.streak} ngày</span>
        </div>

        {rewards.review && (
          <div className="calm-subpanel prReviewBar">
            <span className="prReviewInfo">
              <i className="prDueDot" aria-hidden="true" />
              <strong>Ôn clap</strong>
              <span className="studioMono">{rewards.review}</span>
            </span>
            <Link
              className="prActionLink prArrowLink isWarm"
              to="/practice/clap"
            >
              <span>Mở</span>
              <span className="prArrow" aria-hidden="true">
                →
              </span>
            </Link>
          </div>
        )}
      </section>

      {/* Bottom Scrollable Log Dock Card */}
      <section
        className="calm-card prLogCard"
        aria-label="Lịch sử bài clap và nhật ký XP"
      >
        {/* Sliding-Pill Segmented Control */}
        <div className="prLogTabHead">
          <div
            className="prSegControl"
            role="tablist"
            aria-label="Chọn loại nhật ký"
            ref={tabsWrapRef}
          >
            <span
              className="prSegSlider"
              style={{
                transform: `translateX(${sliderStyle.left}px)`,
                width: `${sliderStyle.width}px`,
              }}
              aria-hidden="true"
            />
            <button
              type="button"
              role="tab"
              data-tab="clap"
              aria-selected={activeTab === "clap"}
              className={activeTab === "clap" ? "isActive" : ""}
              onClick={() => onChangeTab("clap")}
            >
              Lịch sử bài clap ({results.length})
            </button>
            <button
              type="button"
              role="tab"
              data-tab="xp"
              aria-selected={activeTab === "xp"}
              className={activeTab === "xp" ? "isActive" : ""}
              onClick={() => onChangeTab("xp")}
            >
              Nhật ký XP ({rewards.awards.length})
            </button>
          </div>
        </div>

        {/* Independent Internal Scroll Body */}
        <div className="prLogScrollBody" key={activeTab}>
          {activeTab === "clap" ? (
            results.length === 0 ? (
              <div className="prLogEmpty">
                <p>Chưa có lần nộp. Hãy thử chỉnh một nốt đầu tiên.</p>
                <Link
                  className="prActionLink prArrowLink isWarm"
                  to="/practice/clap"
                >
                  <span>Mở bài Căn nhịp</span>
                  <span className="prArrow" aria-hidden="true">
                    →
                  </span>
                </Link>
              </div>
            ) : (
              <div className="prClapList">
                {results.map((r) => {
                  const isOpen = expandedId === r.attempt_id;
                  const clap2 = r.score.notes[3];
                  const offsetMs = clap2
                    ? Math.abs(clap2.tick - 7200) / 4
                    : 0;
                  const stepTicks = (r.score.ppq || 2400) / 4;
                  const isPlayingThis = player.playing === r.attempt_id;

                  return (
                    <article
                      key={r.attempt_id}
                      className={`calm-subpanel prClapAcc${isOpen ? " isOpen" : ""}`}
                    >
                      <button
                        type="button"
                        className="prClapAccHead"
                        aria-expanded={isOpen}
                        onClick={() =>
                          setExpandedId((cur) =>
                            cur === r.attempt_id ? "" : r.attempt_id,
                          )
                        }
                      >
                        <ChevronRight
                          className="prAccChevron"
                          aria-hidden="true"
                        />
                        <div className="prClapAccMeta">
                          <strong className="studioMono">
                            {formatSavedTime(r.saved)}
                          </strong>
                          <span
                            className={`prClapStatus${r.passed ? " isPass" : " isRetry"}`}
                          >
                            {r.passed ? "Đạt mục tiêu" : "Cần thử lại"}
                          </span>
                        </div>
                        <span
                          className={`prXpChip studioMono${(r.xp || 0) > 0 ? " isEarned" : ""}`}
                        >
                          {(r.xp || 0) > 0 ? `+${r.xp} XP` : "0 XP"}
                        </span>
                      </button>

                      <div className="prAccCollapse">
                        <div className="prAccInner">
                          <div className="prClapOffsetRow">
                            <span>Độ lệch nhịp</span>
                            <strong
                              className={`studioMono${r.passed ? " isEmerald" : " isWarm"}`}
                            >
                              {offsetMs} ms → {offsetMs} ms
                            </strong>
                          </div>

                          {/* 16-Step Mini Strip */}
                          <div
                            className="prMiniSteps16"
                            aria-hidden="true"
                          >
                            {Array.from({ length: 16 }, (_, stepIdx) => {
                              const tick = stepIdx * stepTicks;
                              const hasClap = r.score.notes.some(
                                (n) =>
                                  n.track === "Clap" &&
                                  Math.abs(n.tick - tick) < stepTicks / 2,
                              );
                              const isOnTargetBeat =
                                stepIdx === 4 || stepIdx === 12;
                              return (
                                <span
                                  key={stepIdx}
                                  className={
                                    "prStepCell" +
                                    (hasClap
                                      ? isOnTargetBeat
                                        ? " isGood"
                                        : " isOff"
                                      : "")
                                  }
                                />
                              );
                            })}
                          </div>

                          <p className="prClapFeedback">{r.message}</p>

                          <div className="prClapActions">
                            <button
                              type="button"
                              className={`prBtnQuiet prMiniBtn${isPlayingThis ? " isPlaying" : ""}`}
                              onClick={() =>
                                player.play(
                                  { ...r.score, beats: 4 },
                                  r.attempt_id,
                                  false,
                                )
                              }
                            >
                              {isPlayingThis ? (
                                <Square aria-hidden="true" />
                              ) : (
                                <Play aria-hidden="true" />
                              )}
                              <span>
                                {isPlayingThis ? "Dừng nghe" : "Nghe lại"}
                              </span>
                            </button>

                            <Link
                              className="prBtnQuiet prMiniBtn prArrowLink"
                              to="/practice/clap"
                            >
                              <span>Mở bài</span>
                              <span className="prArrow" aria-hidden="true">
                                →
                              </span>
                            </Link>
                          </div>
                        </div>
                      </div>
                    </article>
                  );
                })}
              </div>
            )
          ) : rewards.awards.length === 0 ? (
            <div className="prLogEmpty">
              <p>Chưa có mốc XP nào được ghi nhận.</p>
              <small>
                Hoàn thành bài Căn nhịp tiếng vỗ tay hoặc kỳ ôn đến hạn để nhận
                +5 XP mỗi mốc.
              </small>
            </div>
          ) : (
            <ul className="prXpLogList">
              {rewards.awards.map((a, idx) => (
                <li key={`${a.day}-${a.reason}-${idx}`} className="prXpLogItem">
                  <div className="prXpLogInfo">
                    <strong>{a.reason}</strong>
                    <small>{awardSubline(a.reason)}</small>
                    <span className="prXpLogDate studioMono">{a.day}</span>
                  </div>
                  <span className="prXpChip isEarned studioMono">
                    +{a.xp} XP
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Pinned Bottom Quick Entry */}
        <div className="prLogFooter">
          <Link
            className="prDockFooterLink prArrowLink"
            to="/practice/clap"
          >
            <span className="prDockFooterLeft">
              <Piano aria-hidden="true" />
              <span>Căn nhịp tiếng vỗ tay</span>
            </span>
            <span className="prArrow" aria-hidden="true">
              →
            </span>
          </Link>
        </div>
      </section>
    </aside>
  );
}
