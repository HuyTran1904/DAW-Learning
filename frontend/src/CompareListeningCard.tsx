import { useLayoutEffect, useRef, useState } from "react";
import { Download, Play, Square } from "lucide-react";
import type { Log, Trial } from "./models";
import { saveBlob } from "./song";

export type CompareMode = "ab" | "abx";
export type CompareSource = "A" | "B" | "X";

interface CompareListeningCardProps {
  mode: CompareMode;
  onChangeMode: (next: CompareMode) => void;
  fileA?: File;
  fileB?: File;
  startA: number;
  startB: number;
  loopLength: number;
  hasPreparedBuffers: boolean;
  needsPrepare: boolean;
  busy: boolean;
  active?: CompareSource;
  heard: CompareSource[];
  trial?: Trial;
  score?: number;
  latestSavedLog?: Log;
  lastFeedback?: { ok: boolean; text: string; key: number } | null;
  progressFillRef: React.RefObject<HTMLSpanElement | null>;
  clockTextRef: React.RefObject<HTMLSpanElement | null>;
  onPrimaryAction: () => void;
  onPrepareBlind: () => void;
  onPlaySource: (source: CompareSource) => void;
  onStop: () => void;
  onAnswerBlind: (choice: "A" | "B") => void;
  onRetrySave: () => void;
  onResetPair: () => void;
}

export function CompareListeningCard({
  mode,
  onChangeMode,
  fileA,
  fileB,
  startA,
  startB,
  loopLength,
  hasPreparedBuffers,
  needsPrepare,
  busy,
  active,
  heard,
  trial,
  score,
  latestSavedLog,
  lastFeedback,
  progressFillRef,
  clockTextRef,
  onPrimaryAction,
  onPrepareBlind,
  onPlaySource,
  onStop,
  onAnswerBlind,
  onRetrySave,
  onResetPair,
}: CompareListeningCardProps) {
  const segRef = useRef<HTMLDivElement>(null);
  const [slider, setSlider] = useState({ left: 3, width: 138 });

  const isBlindActive = Boolean(trial && trial.choices.length < 8);
  const isBlindComplete = Boolean(trial && trial.choices.length === 8);
  const effectiveMode: CompareMode = trial ? "abx" : mode;
  const bothFilesSelected = Boolean(fileA && fileB);

  useLayoutEffect(() => {
    const sync = () => {
      const wrap = segRef.current;
      if (!wrap) return;
      const btn = wrap.querySelector<HTMLButtonElement>(
        `button[data-mode="${effectiveMode}"]`,
      );
      if (btn) setSlider({ left: btn.offsetLeft, width: btn.offsetWidth });
    };
    sync();
    window.addEventListener("resize", sync);
    return () => window.removeEventListener("resize", sync);
  }, [effectiveMode]);

  const displayDuration = trial ? trial.cue.duration : loopLength;

  return (
    <section
      className={`calm-card cmpListenCard${isBlindActive ? " isBlindActive" : ""}`}
      aria-label="Bàn nghe trực tiếp A B và ABX"
    >
      {/* Header Row: Mode Segmented Control | Progress Dots (ABX) | Clock & Primary CTA */}
      <div className="cmpListenHead">
        <div
          className="cmpModeSeg"
          role="tablist"
          aria-label="Chế độ nghe so sánh"
          ref={segRef}
        >
          <span
            className="cmpModeSlider"
            style={{
              transform: `translateX(${slider.left}px)`,
              width: `${slider.width}px`,
            }}
            aria-hidden="true"
          />
          <button
            type="button"
            role="tab"
            data-mode="ab"
            aria-selected={effectiveMode === "ab"}
            className={effectiveMode === "ab" ? "isActive" : ""}
            disabled={isBlindActive}
            onClick={() => onChangeMode("ab")}
          >
            So sánh nhanh A / B
          </button>
          <button
            type="button"
            role="tab"
            data-mode="abx"
            aria-selected={effectiveMode === "abx"}
            className={effectiveMode === "abx" ? "isActive" : ""}
            onClick={() => onChangeMode("abx")}
          >
            Kiểm tra mù ABX
          </button>
        </div>

        {/* Center ABX Progress Indicator */}
        {effectiveMode === "abx" && (
          <div className="cmpAbxProgress">
            {isBlindActive && trial ? (
              <>
                <span className="cmpRoundLabel studioMono">
                  Lượt {trial.choices.length + 1} / 8
                </span>
                <div className="cmpDotRow" aria-hidden="true">
                  {Array.from({ length: 8 }, (_, idx) => (
                    <span
                      key={idx}
                      className={
                        "cmpProgDot" +
                        (idx < trial.choices.length
                          ? " isDone"
                          : idx === trial.choices.length
                            ? " isCurrent"
                            : "")
                      }
                    />
                  ))}
                </div>
              </>
            ) : !isBlindComplete ? (
              <div className="cmpDotRow" aria-hidden="true" title="5 mốc khởi động ABX">
                {Array.from({ length: 5 }, (_, idx) => (
                  <span
                    key={idx}
                    className={`cmpProgDot${idx === 0 ? " isCurrent" : ""}`}
                  />
                ))}
              </div>
            ) : null}
          </div>
        )}

        {/* Right: Clock + Single Primary Champagne CTA */}
        <div className="cmpListenHeadRight">
          <span className="cmpClockReadout studioMono">
            <span ref={clockTextRef}>0.00</span> / {displayDuration.toFixed(2)}s
          </span>

          {isBlindActive ? (
            <button
              type="button"
              className="cmpQuietBtn"
              disabled={!active}
              onClick={onStop}
            >
              <Square aria-hidden="true" />
              <span>Dừng</span>
            </button>
          ) : bothFilesSelected && needsPrepare ? (
            <button
              type="button"
              className="cmpBtnChampagne"
              disabled={busy}
              onClick={onPrepareBlind}
            >
              <Play aria-hidden="true" />
              <span>Chuẩn bị nghe</span>
            </button>
          ) : (
            <button
              type="button"
              className="cmpBtnChampagne"
              disabled={busy}
              onClick={active ? onStop : onPrimaryAction}
            >
              {active ? (
                <>
                  <Square aria-hidden="true" />
                  <span>Dừng</span>
                </>
              ) : (
                <>
                  <Play aria-hidden="true" />
                  <span>Phát so sánh</span>
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {/* Blind Complete Summary View (after 8/8 rounds) */}
      {isBlindComplete && trial ? (
        <div className="cmpResultPanel">
          {score === undefined ? (
            <div className="cmpResultTop">
              <p>Chưa lưu được phiên nghe 8 lượt.</p>
              <button
                type="button"
                className="cmpBtnChampagne"
                disabled={busy}
                onClick={onRetrySave}
              >
                Thử lưu lại
              </button>
            </div>
          ) : (
            <>
              <div className="cmpResultTop">
                <div>
                  <span className="cmpResultBadge studioMono">
                    KẾT QUẢ KIỂM TRA MÙ ABX · {trial.cue.matched ? "ĐÃ CÂN ÂM LƯỢNG" : "MỨC GỐC"}
                  </span>
                  <h3>Đúng {score}/8 lượt</h3>
                  <p>
                    Một phiên chưa xác nhận kỹ năng. Hãy thử lại với câu nhạc
                    khác ở cùng mức nghe.
                  </p>
                </div>
                <div className="cmpResultActions">
                  {latestSavedLog && (
                    <button
                      type="button"
                      className="cmpQuietBtn"
                      onClick={() =>
                        saveBlob(
                          new Blob([latestSavedLog.csv], { type: "text/csv" }),
                          "abx.csv",
                        )
                      }
                    >
                      <Download aria-hidden="true" />
                      <span>Xuất CSV</span>
                    </button>
                  )}
                  <button
                    type="button"
                    className="cmpBtnChampagne"
                    disabled={busy}
                    onClick={onResetPair}
                  >
                    Chọn cặp khác
                  </button>
                </div>
              </div>

              <details className="cmpReviewDetails">
                <summary>Nghe lại và đối chiếu 8 lượt</summary>
                <div className="cmpReviewControls">
                  <button
                    type="button"
                    className="cmpQuietBtn"
                    onClick={() => onPlaySource("A")}
                  >
                    Phát lại A
                  </button>
                  <button
                    type="button"
                    className="cmpQuietBtn"
                    onClick={() => onPlaySource("B")}
                  >
                    Phát lại B
                  </button>
                  <button
                    type="button"
                    className="cmpQuietBtn"
                    onClick={onStop}
                  >
                    Dừng nghe lại
                  </button>
                </div>
                <div className="cmpReviewGrid">
                  {trial.actual.map((k, i) => {
                    const ok = trial.choices[i] === k;
                    return (
                      <div key={i} className={`cmpReviewRow${ok ? " isOk" : " isMiss"}`}>
                        <span className="studioMono">
                          Lượt {i + 1} · chọn {trial.choices[i]} · X trùng {k}
                        </span>
                        <button
                          type="button"
                          className="cmpTinyBtn"
                          onClick={() => onPlaySource(k)}
                        >
                          Nghe X lượt {i + 1}
                        </button>
                      </div>
                    );
                  })}
                </div>
              </details>
            </>
          )}
        </div>
      ) : (
        <>
          {/* Tactile Source Pad Grid: 2 spacious cards in Quick A/B, 3 cards in Blind ABX */}
          <div
            className={`cmpPadsGrid${effectiveMode === "abx" ? " isThree" : " isTwo"}`}
          >
            {(effectiveMode === "abx"
              ? (["A", "B", "X"] as const)
              : (["A", "B"] as const)
            ).map((src) => {
              const isPlaying = active === src;
              const isHeard = heard.includes(src);
              const fileObj = src === "A" ? fileA : src === "B" ? fileB : undefined;
              const cueVal = src === "A" ? startA : src === "B" ? startB : null;
              const keyBadge = src === "A" ? "1" : src === "B" ? "2" : "3";
              const titleText =
                src === "X" ? "Nguồn X · Ẩn" : `Bản ${src}`;

              return (
                <button
                  key={src}
                  type="button"
                  aria-label={`Nghe ${src}`}
                  aria-pressed={isPlaying}
                  className={`cmpSourcePad isSrc${src}${isPlaying ? " isPlaying" : ""}${isHeard ? " isHeard" : ""}`}
                  disabled={busy}
                  onClick={() => onPlaySource(src)}
                >
                  <div className="cmpPadTop">
                    <div className="cmpPadTitleRow">
                      <span
                        className={`cmpDot is${src}`}
                        aria-hidden="true"
                      />
                      <strong>{titleText}</strong>
                    </div>
                    <kbd className="cmpKeyCap studioMono">{keyBadge}</kbd>
                  </div>

                  <div className="cmpPadMiddle" aria-hidden="true">
                    {isPlaying ? (
                      <div className="cmpPlayingState">
                        <span className="cmpMiniEq">
                          <i />
                          <i />
                          <i />
                        </span>
                        <span>Đang nghe</span>
                      </div>
                    ) : isBlindActive ? (
                      <span className="cmpHeardState">
                        {isHeard ? "Đã nghe nguồn này" : "Bấm để nghe"}
                      </span>
                    ) : null}
                  </div>

                  <div className="cmpPadBottom">
                    {isBlindActive ? (
                      <>
                        <span className="cmpPadSub">
                          {src === "X"
                            ? "Nguồn ẩn ngẫu nhiên (A hoặc B)"
                            : `Nguồn chuẩn ${src} · ${trial?.cue.matched ? "Đã cân mức" : "Mức gốc"}`}
                        </span>
                        <span className="cmpPadMeta studioMono">
                          Đoạn {displayDuration.toFixed(1)}s
                        </span>
                      </>
                    ) : (
                      <>
                        <span className="cmpPadSub">
                          {src === "X"
                            ? hasPreparedBuffers
                              ? "Sẵn sàng kiểm tra mù 8 lượt"
                              : "Nạp 2 tệp rồi bấm Chuẩn bị nghe"
                            : fileObj
                              ? fileObj.name
                              : "Bấm chọn hoặc thử cặp mẫu A/B"}
                        </span>
                        <span className="cmpPadMeta studioMono">
                          {cueVal !== null
                            ? `Mốc ${cueVal.toFixed(1)}s`
                            : `Lặp ${displayDuration.toFixed(1)}s`}
                        </span>
                      </>
                    )}
                  </div>
                </button>
              );
            })}
          </div>

          {/* Ultra-thin 3px 60fps Loop Progress Bar */}
          <div className="cmpLoopBarTrack" aria-hidden="true">
            <span className="cmpLoopBarFill" ref={progressFillRef} />
          </div>

          {/* Subtle ABX Decision Row or Quick A/B Footer */}
          {effectiveMode === "abx" ? (
            <div className="cmpAbxFooter">
              {isBlindActive ? (
                <>
                  <div className="cmpDecisionRow">
                    <button
                      type="button"
                      className="cmpDecisionBtn isA"
                      disabled={heard.length < 3 || busy}
                      onClick={() => onAnswerBlind("A")}
                    >
                      <span>Chốt: X là A</span>
                      <kbd className="studioMono">A</kbd>
                    </button>
                    <button
                      type="button"
                      className="cmpDecisionBtn isB"
                      disabled={heard.length < 3 || busy}
                      onClick={() => onAnswerBlind("B")}
                    >
                      <span>Chốt: X là B</span>
                      <kbd className="studioMono">B</kbd>
                    </button>
                  </div>
                  <div className="cmpBlindFootMeta">
                    <span>
                      {heard.length < 3
                        ? `Nghe đủ cả 3 nguồn A, B và X để mở khóa nút chốt (${heard.length}/3).`
                        : "Đã nghe đủ 3 nguồn — chọn đáp án khớp với X."}
                    </span>
                    <button
                      type="button"
                      className="cmpTextLinkBtn"
                      onClick={onResetPair}
                    >
                      Chọn cặp khác
                    </button>
                  </div>
                </>
              ) : (
                <div className="cmpQuickFooter">
                  <span>
                    {bothFilesSelected
                      ? "Bấm Chuẩn bị nghe để bắt đầu bài kiểm tra mù 8 lượt công bằng."
                      : "Chọn Bản A & Bản B (hoặc bấm Thử cặp mẫu A/B) rồi bắt đầu kiểm tra mù."}
                  </span>
                  {bothFilesSelected && (
                    <button
                      type="button"
                      className="cmpWarmLinkBtn"
                      disabled={busy}
                      onClick={onPrepareBlind}
                    >
                      Bắt đầu kiểm tra mù 8 lượt →
                    </button>
                  )}
                </div>
              )}
            </div>
          ) : (
            <div className="cmpQuickFooter">
              <span>
                Nhấn phím <kbd className="studioMono">1</kbd> và{" "}
                <kbd className="studioMono">2</kbd> (hoặc{" "}
                <kbd className="studioMono">Tab</kbd>) để chuyển mượt A ↔ B mà
                không ngắt nhịp.
              </span>
              <button
                type="button"
                className="cmpWarmLinkBtn"
                onClick={() => onChangeMode("abx")}
              >
                Thử kiểm tra mù ABX →
              </button>
            </div>
          )}

          {lastFeedback && (
            <div
              key={lastFeedback.key}
              className={`cmpFeedbackBanner${lastFeedback.ok ? " isOk" : " isMiss"}`}
              aria-live="polite"
            >
              {lastFeedback.text}
            </div>
          )}
        </>
      )}
    </section>
  );
}
