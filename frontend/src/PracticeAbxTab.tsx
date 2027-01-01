import type { CSSProperties, RefObject } from "react";
import { Link } from "react-router-dom";
import {
  FastForward,
  Pause,
  Play,
  Repeat2,
  Rewind,
  SkipBack,
  Volume2,
} from "lucide-react";
import { DailyEqualizer } from "./DailyEqualizer";
import type { Deck } from "./deck";
import type { DailyTrial as Trial } from "./models";

export function PracticeAbxTab({
  deck,
  trial,
  waves,
  playing,
  loop,
  bounds,
  speedVal,
  volPct,
  done,
  study,
  correct,
  busy,
  missing,
  error,
  hasRetries,
  seekRef,
  clockRef,
  lineRef,
  onPlay,
  onPause,
  onMove,
  onToggleLoop,
  onRangeChange,
  onSpeedChange,
  onVolumeChange,
  onAnswer,
  onNewRound,
  onRetry,
}: {
  deck: Deck;
  trial: Trial;
  waves: string[];
  playing: number;
  loop: boolean;
  bounds: number[];
  speedVal: number;
  volPct: number;
  done: boolean;
  study: boolean;
  correct: boolean;
  busy: boolean;
  missing: readonly string[];
  error: string;
  hasRetries: boolean;
  seekRef: RefObject<HTMLInputElement | null>;
  clockRef: RefObject<HTMLOutputElement | null>;
  lineRef: RefObject<HTMLDivElement | null>;
  onPlay: (i: number) => void;
  onPause: () => void;
  onMove: (t: number) => void;
  onToggleLoop: () => void;
  onRangeChange: (idx: number, val: number) => void;
  onSpeedChange: (spd: number) => void;
  onVolumeChange: (pct: number) => void;
  onAnswer: (guess: string) => void;
  onNewRound: () => void;
  onRetry: () => void;
}) {
  const loopLeftPct = bounds[0] * 25;
  const loopWidthPct = Math.max(4, (bounds[1] - bounds[0]) * 25);
  const roundNum = Math.min(3, trial.today + (done ? 0 : 1));

  return (
    <div className="calmPracticeTabBody calmTabEnter">
      {/* 1. Dual Waveform + Custom Calm Transport + A/B/X Console */}
      <section className="wave calmStageCard calmAbxCard">
        <div className="calmAbxHeader">
          <div className="calmAbxTitleRow">
            <h2>Nhận biết thay đổi EQ · ABX</h2>
            <span className="calmRoundPill studioMono">Lượt {roundNum}/3</span>
          </div>

          <div className="strip limits calmAbxTopControls">
            {bounds.map((v, i) => (
              <label key={i} className="calmCompactInputPill">
                <span>{i ? "Cuối" : "Đầu"} (s)</span>
                <input
                  type="number"
                  min={0}
                  max={4}
                  step={0.1}
                  key={v}
                  defaultValue={v}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") e.currentTarget.blur();
                  }}
                  onBlur={(e) => {
                    const n = +e.target.value;
                    if (
                      !e.target.value ||
                      n < 0 ||
                      n > 4 ||
                      (i ? n - deck.left : deck.right - n) < 0.09999
                    ) {
                      e.target.value = String(v);
                      return;
                    }
                    onRangeChange(i, n);
                  }}
                />
              </label>
            ))}
            <span
              className="calmRmsChip"
              tabIndex={0}
              title="Hai bản có cùng mức năng lượng trung bình"
              aria-label="RMS · Hai bản có cùng mức năng lượng trung bình"
            >
              Cân mức RMS
            </span>
            <Link className="calmOwnFileBtn" to="/studio/compare">
              Dùng tệp của tôi
            </Link>
          </div>
        </div>

        {/* Dual Waveform Monitor (Source A Cyan + Source B Violet) */}
        <div className="monitor calmWaveMonitor">
          <div className="waves calmDualWaves">
            {waves.map((w, i) => (
              <div
                key={i}
                className={
                  "calmWaveLane " +
                  (i ? "isSourceB" : "isSourceA") +
                  (playing === i ? " isActiveLane" : "")
                }
              >
                <div className="calmWaveLaneMeta" aria-hidden="true">
                  <span>
                    <i className={"laneDot " + (i ? "b" : "a")} />
                    {i === 0
                      ? "Source A · Bản gốc"
                      : done
                        ? "Source B · −6 dB @ 2.5 kHz"
                        : "Source B · Bản chỉnh EQ"}
                  </span>
                  {i === 0 && loop && (
                    <span className="calmLoopTag studioMono">
                      LOOP {bounds[0].toFixed(1)}s–{bounds[1].toFixed(1)}s
                    </span>
                  )}
                </div>
                <div className="calmWaveSvgBox">
                  {loop && (
                    <span
                      className={"calmLoopMask " + (i ? "b" : "a")}
                      style={{
                        left: `${loopLeftPct}%`,
                        width: `${loopWidthPct}%`,
                      }}
                      aria-hidden="true"
                    />
                  )}
                  <svg viewBox="0 0 480 56" preserveAspectRatio="none">
                    <line
                      x1="0"
                      x2="480"
                      y1="28"
                      y2="28"
                      stroke="rgba(255,255,255,0.08)"
                      strokeWidth="0.6"
                    />
                    <path
                      d={w}
                      stroke={i ? "#a78bfa" : "#38bdf8"}
                      strokeWidth="1.25"
                    />
                  </svg>
                </div>
              </div>
            ))}
            <i className="inMark" style={{ left: bounds[0] * 25 + "%" }} />
            <i
              className="outMark"
              style={{ right: (4 - bounds[1]) * 25 + "%" }}
            />
            <div className="needle" ref={lineRef} />
          </div>

          {/* Custom Calm Transport Strip (No neon green / bright blue!) */}
          <div className="strip transport calmAbxTransport">
            <output ref={clockRef} className="calmAbxClock studioMono">
              0.00 / 4.00 s
            </output>
            <button
              type="button"
              className="calmIconBtn"
              aria-label="Về đầu đoạn"
              onClick={() => onMove(deck.left)}
            >
              <SkipBack />
            </button>
            <button
              type="button"
              className="calmIconBtn"
              aria-label="Lùi nửa giây"
              onClick={() => onMove(Math.max(deck.left, deck.position() - 0.5))}
            >
              <Rewind />
            </button>
            <button
              type="button"
              className="cta calmChampagnePlay"
              aria-label={playing >= 0 ? "Tạm dừng" : "Phát mẫu"}
              onClick={() => (playing >= 0 ? onPause() : onPlay(deck.selected))}
            >
              {playing >= 0 ? <Pause /> : <Play />}
            </button>
            <button
              type="button"
              className="calmIconBtn"
              aria-label="Tiến nửa giây"
              onClick={() =>
                onMove(Math.min(deck.right - 0.01, deck.position() + 0.5))
              }
            >
              <FastForward />
            </button>
            <button
              type="button"
              className={"calmIconBtn" + (loop ? " isOn" : "")}
              aria-label="Lặp đoạn"
              aria-pressed={loop}
              onClick={onToggleLoop}
            >
              <Repeat2 />
            </button>

            <input
              ref={seekRef}
              className="calmNeutralSlider calmSeekSlider"
              aria-label="Tua"
              type="range"
              min={0}
              max={4}
              step={0.01}
              defaultValue={0}
              style={{ "--played": "0%" } as CSSProperties}
              onChange={(e) =>
                onMove(
                  Math.max(deck.left, Math.min(deck.right, +e.target.value)),
                )
              }
            />

            <div className="calmSpeedSeg" aria-hidden="true">
              {[0.75, 1, 1.25].map((v) => (
                <button
                  type="button"
                  key={v}
                  className={speedVal === v ? "isActive" : ""}
                  onClick={() => onSpeedChange(v)}
                >
                  {v}x
                </button>
              ))}
            </div>
            <select
              title="Thay tốc độ sẽ đổi cả cao độ"
              className="srOnlySelect"
              aria-label="Tốc độ phát"
              value={String(speedVal)}
              onChange={(e) => onSpeedChange(Number(e.target.value))}
            >
              {[0.75, 1, 1.25].map((v) => (
                <option key={v} value={v}>
                  {v}×
                </option>
              ))}
            </select>

            <div className="calmVolCluster">
              <Volume2 className="calmVolIcon" aria-hidden="true" />
              <input
                className="calmNeutralSlider calmVolSlider"
                aria-label="Âm lượng"
                type="range"
                min={0}
                max={100}
                value={volPct}
                style={{ "--fill": `${volPct}%` } as CSSProperties}
                onChange={(e) => onVolumeChange(+e.target.value)}
              />
            </div>
          </div>
        </div>

        {/* 3 Large Source Cards: Nghe A [1], Nghe B [2], Nghe X [3] */}
        <div className="sources calmSourceGrid">
          {["A", "B", "X"].map((n, i) => {
            const isPlaying = playing === i;
            const heard = trial.heard.includes(n);
            return (
              <button
                type="button"
                key={n}
                className={
                  "proSourceBtn calmSourceCard src" +
                  n +
                  (isPlaying ? " isPlaying" : "") +
                  (heard ? " isHeard" : "")
                }
                aria-label={"Nghe " + n}
                aria-pressed={isPlaying}
                onClick={() => onPlay(i)}
              >
                <div className="calmSourceLeft">
                  <span className="calmSourceTitle">
                    <i className={"sourceDot " + n.toLowerCase()} />
                    <strong>
                      {heard ? "✓ " : ""}Nghe {n}
                    </strong>
                  </span>
                  <small>
                    {["Bản gốc · 0 dB", "Bản chỉnh EQ", "Nguồn ẩn (ABX)"][i]}
                  </small>
                </div>

                <div className="calmSourceRight" aria-hidden="true">
                  {isPlaying && (
                    <span className="calmLiveEqBars">
                      <i />
                      <i />
                      <i />
                    </span>
                  )}
                  <kbd>{i + 1}</kbd>
                </div>
              </button>
            );
          })}
        </div>

        {/* Answer Row: X giống A [A] / X giống B [B] + Footer Status */}
        <div
          className={
            "strip answers calmAbxAnswers" +
            (done
              ? " isDone" +
                (study ? " isStudy" : correct ? " isCorrect" : " isWrong")
              : "")
          }
        >
          {done ? (
            <div className="calmResultRow">
              <div className="calmResultCopy">
                <b>
                  {study ? "Tự học" : correct ? "Chính xác" : "Chưa đúng"} · X
                  là {trial.answer}
                </b>
                <span>B cắt −6 dB @ 2.5 kHz (Q 1) trước cân mức RMS.</span>
              </div>
              <button
                type="button"
                className="cta calmChampagneBtn"
                onClick={onNewRound}
              >
                Lượt mới
              </button>
            </div>
          ) : (
            <>
              <div className="calmChoicePair">
                {["A", "B"].map((n) => (
                  <button
                    type="button"
                    key={n}
                    className={"calmChoiceBtn choice" + n}
                    disabled={busy || missing.length > 0}
                    onClick={() => onAnswer(n)}
                  >
                    <span>X giống {n}</span>
                    <kbd aria-hidden="true">{n}</kbd>
                  </button>
                ))}
              </div>
              <div className="calmAbxStatusFoot">
                <div className="listenHint" role="status">
                  Đã phát {trial.heard.length}/3 nguồn ·{" "}
                  {missing.length
                    ? "Còn " + missing.join(", ")
                    : "Sẵn sàng chốt đáp án"}
                </div>
                <button
                  type="button"
                  className="calmRevealLinkBtn"
                  disabled={busy}
                  onClick={() => onAnswer("study")}
                >
                  Xem lời giải
                </button>
              </div>
            </>
          )}
        </div>

        {error && (
          <p className="calmAbxError" role="alert">
            {error}
            {hasRetries && (
              <button type="button" onClick={onRetry}>
                Thử lại
              </button>
            )}
          </p>
        )}
      </section>

      {/* 2. Full-Width Spectrum Analyzer (100% left column width) */}
      <DailyEqualizer deck={deck} trial={trial} play={onPlay} />
    </div>
  );
}
