import { useEffect, useRef, useState, type ReactNode } from "react";
import { claimPlayback, observePlayback } from "./playbackFocus";
import { usePlayer } from "./audio";
import type { Lesson, Score } from "./models";

type SourceKey = "A" | "B" | "X";

export function TodayAbxConsole({
  nextLesson,
  eqToday,
  launch,
  targetScore,
}: {
  nextLesson?: Lesson;
  eqToday: number;
  launch: ReactNode;
  targetScore: Score;
}) {
  const { play: playClap, playing: clapPlaying, deviceError } = usePlayer();
  const [activeSrc, setActiveSrc] = useState<SourceKey | null>(null);
  const [hiddenTarget, setHiddenTarget] = useState<"A" | "B">("B");
  const [feedback, setFeedback] = useState<string>("");
  const [meterDb, setMeterDb] = useState<number | null>(null);

  const ctxRef = useRef<AudioContext | null>(null);
  const stopTimerRef = useRef<number>(0);
  const tokenRef = useRef<object>({});

  function stopPreview() {
    window.clearTimeout(stopTimerRef.current);
    setActiveSrc(null);
    setMeterDb(null);
  }

  async function audition(src: SourceKey) {
    if (activeSrc === src) {
      stopPreview();
      return;
    }
    const Ctor =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext })
        .webkitAudioContext;
    if (!Ctor) return;
    if (!ctxRef.current) {
      ctxRef.current = new Ctor();
    }
    const ctx = ctxRef.current;
    if (ctx.state === "suspended") {
      try {
        await ctx.resume();
      } catch {
        return;
      }
    }
    claimPlayback(tokenRef.current);
    window.clearTimeout(stopTimerRef.current);

    const boosted = src === "B" || (src === "X" && hiddenTarget === "B");
    const now = ctx.currentTime + 0.01;

    // Synthesize rich transient + airy chord burst so +6 dB @ 3.2 kHz Bell stands out clearly
    const eq = ctx.createBiquadFilter();
    eq.type = "peaking";
    eq.frequency.setValueAtTime(3200, now);
    eq.Q.setValueAtTime(1.4, now);
    eq.gain.setValueAtTime(boosted ? 6.0 : 0.0, now);

    const master = ctx.createGain();
    master.gain.setValueAtTime(boosted ? 0.34 : 0.38, now);
    master.gain.exponentialRampToValueAtTime(0.001, now + 0.85);
    eq.connect(master).connect(ctx.destination);

    // Bright snare/clap transient burst
    const len = Math.floor(ctx.sampleRate * 0.22);
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (ctx.sampleRate * 0.045));
    }
    const noise = ctx.createBufferSource();
    noise.buffer = buf;
    noise.connect(eq);
    noise.start(now);

    // Harmonic triad partials with overtones reaching 3.2 kHz
    for (const hz of [261.63, 329.63, 392.0, 783.99]) {
      const osc = ctx.createOscillator();
      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(hz, now);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.08, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.78);
      osc.connect(g).connect(eq);
      osc.start(now);
      osc.stop(now + 0.8);
    }

    setActiveSrc(src);
    setMeterDb(boosted ? -4.8 : -6.2);
    stopTimerRef.current = window.setTimeout(() => {
      setActiveSrc(null);
      setMeterDb(null);
    }, 860);
  }

  function guess(choice: "A" | "B") {
    const ok = choice === hiddenTarget;
    setFeedback(
      ok
        ? `Chính xác · X khớp ${hiddenTarget} (Bell 3.2 kHz)`
        : `Chưa khớp · X là ${hiddenTarget}. Nghe lại A/B`,
    );
    setHiddenTarget(Math.random() < 0.5 ? "A" : "B");
  }

  // Keyboard shortcuts 1 / 2 / 3 on /today
  useEffect(() => {
    const release = observePlayback(tokenRef.current, stopPreview);
    const onKey = (e: KeyboardEvent) => {
      if (document.querySelector("dialog[open]")) return;
      const el = e.target as HTMLElement | null;
      if (el && el.matches("input,textarea,select,[contenteditable]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key === "1") void audition("A");
      else if (e.key === "2") void audition("B");
      else if (e.key === "3") void audition("X");
    };
    window.addEventListener("keydown", onKey);
    return () => {
      release();
      window.removeEventListener("keydown", onKey);
      window.clearTimeout(stopTimerRef.current);
      void ctxRef.current?.close().catch(() => {});
      ctxRef.current = null;
    };
  }, [activeSrc, hiddenTarget]);

  const isLive = activeSrc !== null || !!clapPlaying;
  const liveDb = clapPlaying ? -5.4 : meterDb;
  const litBars = isLive ? (liveDb && liveDb > -5.5 ? 10 : 8) : 0;

  const headingTitle = nextLesson ? nextLesson.title : "Phân biệt EQ · ";

  const eyebrow = nextLesson
    ? `BÀI BỔ TRỢ · ${nextLesson.minutes} PHÚT · ${nextLesson.steps}/3 BƯỚC`
    : "TỰ LUYỆN · CONSOLE ABX";

  const subCopy = nextLesson
    ? nextLesson.objective
    : "Nghe A và B rồi tìm bản giống X.";

  return (
    <section className="hero todayAbxConsoleCard">
      {/* Left Zone: Mission Title & Primary Action */}
      <div className="abxLeftCol">
        <b className="abxEyebrow">{eyebrow}</b>
        <h2>
          {headingTitle}
          {!nextLesson && (
            <span className="abxCountAccent">
              <span className="studioMono">{eqToday}/3</span> lượt
            </span>
          )}
        </h2>
        <p className="abxSubtitle">{subCopy}</p>
        {feedback && (
          <small className="abxQuickFeedback" role="status">
            {feedback}
          </small>
        )}

        <div className="abxActionFooter">
          {launch}
          {!nextLesson && (
            <button
              type="button"
              className="abxSampleClapBtn"
              aria-pressed={!!clapPlaying}
              onClick={() => playClap(targetScore, "Mẫu", true)}
            >
              {clapPlaying ? "Dừng mẫu" : "Nghe mẫu"}
            </button>
          )}
        </div>
        {deviceError && <p role="alert">{deviceError}</p>}
      </div>

      {/* Center Zone: Mini Bell EQ Plot + Live A/B/X Switcher (Zero Dead Space!) */}
      <div className="abxCenterDeck">
        <div className="miniEqPlotBox">
          <div className="miniEqTopMeta studioMono" aria-hidden="true">
            <span className="eqBellTag">Bell 3.2 kHz · +6.0 dB</span>
            <span className="eqQTag">Q 1.4</span>
          </div>
          <svg
            viewBox="0 0 260 76"
            className="miniEqSvg"
            aria-label="Đường cong Bell EQ 3.2 kHz"
          >
            <defs>
              <linearGradient id="todayEqBellFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#ec4899" stopOpacity="0.34" />
                <stop offset="100%" stopColor="#a855f7" stopOpacity="0.0" />
              </linearGradient>
            </defs>
            {[18, 38, 58].map((y) => (
              <line
                key={y}
                x1="8"
                x2="252"
                y1={y}
                y2={y}
                stroke="rgba(255,255,255,0.055)"
              />
            ))}
            {[55, 128, 184, 232].map((x) => (
              <line
                key={x}
                x1={x}
                x2={x}
                y1="8"
                y2="62"
                stroke="rgba(255,255,255,0.05)"
              />
            ))}
            {/* Reference Flat A Line */}
            <line
              x1="8"
              x2="252"
              y1="46"
              y2="46"
              stroke={activeSrc === "A" ? "#38bdf8" : "rgba(56,189,248,0.28)"}
              strokeWidth={activeSrc === "A" ? "1.8" : "1"}
              strokeDasharray="3 3"
            />
            {/* Bell Boost B Curve @ 3.2kHz */}
            <path
              d="M 8 46 L 104 46 C 142 46, 158 17, 184 17 C 208 17, 222 45, 252 46 L 252 60 L 8 60 Z"
              fill="url(#todayEqBellFill)"
            />
            <path
              d="M 8 46 L 104 46 C 142 46, 158 17, 184 17 C 208 17, 222 45, 252 46"
              fill="none"
              stroke={activeSrc === "B" ? "#f472b6" : "#ec4899"}
              strokeWidth="2.1"
            />
            <circle cx="184" cy="17" r="6" fill="rgba(244,114,182,0.26)" />
            <circle
              cx="184"
              cy="17"
              r="3.3"
              fill="#fbcfe8"
              stroke="#ec4899"
              strokeWidth="1.2"
            />
            <g
              fill="#6f7a90"
              fontSize="8"
              fontFamily="JetBrains Mono, monospace"
            >
              <text x="55" y="72" textAnchor="middle">
                100
              </text>
              <text x="128" y="72" textAnchor="middle">
                1k
              </text>
              <text x="184" y="72" textAnchor="middle">
                3.2k
              </text>
              <text x="232" y="72" textAnchor="middle">
                16k
              </text>
            </g>
          </svg>
        </div>

        <div className="miniAbxSwitchRow" role="group" aria-label="Nghe thử A B X">
          {(["A", "B", "X"] as const).map((k, idx) => (
            <button
              key={k}
              type="button"
              className={`miniAbxKey src${k}` + (activeSrc === k ? " active" : "")}
              aria-pressed={activeSrc === k}
              onClick={() => void audition(k)}
            >
              <strong>{k}</strong>
              <span className="studioMono">[{idx + 1}]</span>
            </button>
          ))}
        </div>

        <div className="miniAbxGuessRow">
          <button type="button" onClick={() => guess("A")}>
            X giống A
          </button>
          <button type="button" onClick={() => guess("B")}>
            X giống B
          </button>
        </div>
      </div>

      {/* Right Zone: Precision Tick-Ring Rotary Dial + 12-Segment Studio Signal Meter */}
      <div className="abxRightHardware" aria-hidden="true">
        <div className="abxDialUnit">
          <svg viewBox="0 0 80 80" className="abxDialSvg">
            {/* Outer studio tick ring (21 calibrated ticks from -135deg to +135deg) */}
            {Array.from({ length: 21 }, (_, idx) => {
              const deg = -135 + idx * 13.5;
              const major = idx % 5 === 0;
              const hot = idx >= 15;
              return (
                <line
                  key={idx}
                  x1="40"
                  y1={major ? "4.5" : "6.5"}
                  x2="40"
                  y2="11"
                  stroke={
                    hot
                      ? "rgba(251, 191, 36, 0.52)"
                      : major
                        ? "rgba(255, 255, 255, 0.38)"
                        : "rgba(255, 255, 255, 0.18)"
                  }
                  strokeWidth={major ? "1.6" : "1.1"}
                  strokeLinecap="round"
                  transform={`rotate(${deg} 40 40)`}
                />
              );
            })}
            <circle
              cx="40"
              cy="40"
              r="25"
              fill="#131a28"
              stroke="rgba(255, 255, 255, 0.2)"
              strokeWidth="1.5"
            />
            <circle
              cx="40"
              cy="40"
              r="19.5"
              fill="#0d121d"
              stroke="rgba(251, 191, 36, 0.28)"
              strokeWidth="1.1"
              strokeDasharray="2.5 2.5"
            />
            <g transform={`rotate(${isLive ? 38 : 26} 40 40)`}>
              <line
                x1="40"
                y1="40"
                x2="40"
                y2="21"
                stroke="#e5c17a"
                strokeWidth="2.4"
                strokeLinecap="round"
              />
              <circle cx="40" cy="21" r="1.8" fill="#f5e1b5" />
            </g>
            <circle
              cx="40"
              cy="40"
              r="3.4"
              fill="#151922"
              stroke="#e5c17a"
              strokeWidth="1.3"
            />
          </svg>
          <div className="abxDialCaption">
            <small>Luyện tập</small>
            <strong>Theo bài</strong>
          </div>
        </div>

        <div className="abxSignalMeter">
          <div className="abxMeterTop">
            <small>TÍN HIỆU</small>
            <span className="studioMono">
              {liveDb != null ? `${liveDb.toFixed(1)} dB` : "Đang dừng"}
            </span>
          </div>
          <div className="abxMeterSegments">
            {Array.from({ length: 12 }, (_, i) => (
              <span
                key={i}
                className={
                  "seg" +
                  (i >= 9 ? " headroomSlot" : "") +
                  (i < litBars
                    ? i >= 9
                      ? " on amber"
                      : " on emerald"
                    : "")
                }
              />
            ))}
          </div>
          <div className="abxMeterTicks studioMono">
            <span>-24</span>
            <span>-12</span>
            <span>0 dB</span>
          </div>
        </div>
      </div>
    </section>
  );
}
