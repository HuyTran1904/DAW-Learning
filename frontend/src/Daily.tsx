import { useEffect, useRef, useState } from "react";
import { claimPlayback, observePlayback } from "./playbackFocus";
import { nextAction } from "./plan";
import { MixCoach } from "./MixCoach";
import { DailyDrums } from "./DailyDrums";
import { DailyEqualizer } from "./DailyEqualizer";
import { Link, useLocation, useNavigationType } from "react-router-dom";
import {
  SkipBack,
  Rewind,
  FastForward,
  Volume2,
  ChartNoAxesColumn,
  AudioLines,
  Pause,
  Play,
  Repeat2,
} from "lucide-react";
import { MIN_PLAY_MS, sources } from "./playback";
import { Deck } from "./deck";
import type { Library, DailyTrial as Trial } from "./models";
import { request } from "./http";
import "./daily.css";
import "./console.css";
import "./styles/practice-lab.css";

const WAVE_BARS = 240;
const TIME_TICKS = ["0.00s", "0.50s", "1.00s", "1.50s", "2.00s", "2.50s", "3.00s", "3.50s", "4.00s"];

function wave(clip: AudioBuffer, scale: number) {
  const d = clip.getChannelData(0);
  return Array.from({ length: WAVE_BARS }, (_, i) => {
    const startIdx = Math.floor((i * d.length) / WAVE_BARS);
    const endIdx = Math.max(startIdx + 1, Math.floor(((i + 1) * d.length) / WAVE_BARS));
    let maxAbs = 0;
    for (let j = startIdx; j < endIdx; j++) {
      const v = Math.abs(d[j]);
      if (v > maxAbs) maxAbs = v;
    }
    const peak = Math.max(0.8, Math.min(25, maxAbs * scale));
    const x = (i * 480) / WAVE_BARS + 1;
    return `M${x.toFixed(1)} ${(28 - peak).toFixed(1)}v${(2 * peak).toFixed(1)}`;
  }).join("");
}

export function Daily({ data }: { data: Library }) {
  const location = useLocation();
  const navigation = useNavigationType();
  const advance = useRef(navigation === "PUSH" && location.state?.advance);
  const [asking, ask] = useState(false);
  const [restored, resetNotice] = useState(
    () => !!sessionStorage.getItem("dailyEQ"),
  );
  const [attempt, retryLoad] = useState(0);
  const [id, next] = useState(
    () => sessionStorage.getItem("dailyEQ") || crypto.randomUUID(),
  );
  const [trial, set] = useState<Trial>(),
    [deck, ready] = useState<Deck>(),
    [error, say] = useState(""),
    [busy, wait] = useState(false);
  const [playing, mark] = useState(-1),
    [loop, repeat] = useState(true),
    [bounds, range] = useState([0, 4]),
    [speedVal, setSpeedVal] = useState(1),
    [volPct, setVolPct] = useState(64);
  const retries = useRef(new Map<number, () => void>());
  const seek = useRef<HTMLInputElement>(null),
    clock = useRef<HTMLOutputElement>(null),
    line = useRef<HTMLDivElement>(null),
    [waves, show] = useState<string[]>([]);
  useEffect(() => {
    const d = new Deck((i) => {
      if (!alive) return;
      const source = sources[i];
      const send = () =>
        request<Trial>("daily/" + id + "/played", "POST", {
          source,
          milliseconds: MIN_PLAY_MS,
        })
          .then((t) => {
            if (!alive) return;
            set((old) =>
              old?.answer
                ? old
                : old
                  ? { ...old, heard: [...new Set([...old.heard, ...t.heard])] }
                  : t,
            );
            retries.current.delete(i);
            if (!retries.current.size) say("");
          })
          .catch(() => {
            if (alive) {
              retries.current.set(i, send);
              say("Chưa lưu được lượt phát.");
            }
          });
      void send();
    });
    d.error = (text) => {
      if (alive) {
        say(text);
        window.dispatchEvent(new Event("deckstop"));
      }
    };
    retries.current.clear();
    let alive = true;
    sessionStorage.setItem("dailyEQ", id);
    request<Trial>("daily/" + id, "POST")
      .then(async (t) => {
        if (!alive) return;
        if (advance.current && t.answer) {
          advance.current = false;
          newRound();
          return;
        }
        advance.current = false;
        await d.load(id);
        if (alive) {
          set(t);
          const pair = d.clips.slice(0, 2);
          const peak = Math.max(
            ...pair.map((clip) =>
              clip
                .getChannelData(0)
                .reduce((v, x) => Math.max(v, Math.abs(x)), 0),
            ),
          );
          show(pair.map((clip) => wave(clip, 24 / (peak || 1))));
          ready(d);
        }
      })
      .catch(() => {
        if (alive) say("Không mở được mẫu. Hãy tải lại trang.");
      });
    function stop() {
      d.stop();
      d.silence();
      mark(-1);
      window.dispatchEvent(new Event("deckstop"));
    }
    let timer = 0;
    let sequence = 0;
    function sync() {
      const current = ++sequence;
      void request<Trial>("daily/" + id, "POST")
        .then((t) => {
          if (alive && current === sequence)
            set((previous) => (previous?.answer && !t.answer ? previous : t));
        })
        .catch(() => {
          if (alive) say("Chưa cập nhật được tiến độ. Hãy kiểm tra kết nối.");
        });
    }
    function midnight() {
      const day = 86400000;
      timer = window.setTimeout(
        () => {
          sync();
          midnight();
        },
        day - ((Date.now() + 7 * 3600000) % day) + 1000,
      );
    }
    midnight();
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") {
        stop();
        paint(d.offset);
      }
    }
    const release = observePlayback(d, stop);
    window.addEventListener("keydown", escape);
    window.addEventListener("focus", sync);
    window.addEventListener("blur", stop);
    window.addEventListener("pagehide", stop);
    return () => {
      release();
      d.close();
      alive = false;
      window.clearTimeout(timer);
      window.removeEventListener("keydown", escape);
      window.removeEventListener("focus", sync);
      window.removeEventListener("pagehide", stop);
      window.removeEventListener("blur", stop);
    };
  }, [id, attempt]);
  function newRound() {
    ask(false);
    resetNotice(false);
    say("");
    ready(undefined);
    set(undefined);
    repeat(true);
    range([0, 4]);
    setSpeedVal(1);
    mark(-1);
    next(crypto.randomUUID());
  }
  function paint(t: number) {
    if (seek.current) {
      seek.current.value = String(t);
      seek.current.style.setProperty("--played", t * 25 + "%");
    }
    if (clock.current) clock.current.value = t.toFixed(2) + " / 4 s";
    if (line.current) line.current.style.left = t * 25 + "%";
  }
  useEffect(() => {
    if (!deck || playing < 0) return;
    let frame = 0;
    function tick() {
      deck!.measure();
      paint(deck!.position());
      frame = requestAnimationFrame(tick);
    }
    tick();
    return () => cancelAnimationFrame(frame);
  }, [deck, playing]);
  if (!deck || !trial)
    return (
      <p role="status">
        {error || "Đang chuẩn bị mẫu nghe…"}
        {error && (
          <button
            onClick={() => {
              say("");
              retryLoad((x) => x + 1);
            }}
          >
            Thử lại
          </button>
        )}
      </p>
    );
  function pause() {
    deck!.stop();
    mark(-1);
    paint(deck!.offset);
  }
  function play(i: number) {
    if (!retries.current.size) say("");
    window.dispatchEvent(new Event("deckstop"));
    claimPlayback(deck!);
    try {
      deck!.play(
        i,
        () => {
          mark(-1);
          paint(deck!.offset);
        },
        () => {
          mark(-1);
          say("Trình duyệt chặn âm thanh. Bấm phát để thử lại.");
        },
      );
      mark(i);
    } catch {
      pause();
      say("Chưa mở được thiết bị âm thanh. Kiểm tra đầu ra rồi thử lại.");
    }
  }
  function move(t: number) {
    pause();
    deck!.offset = t;
    paint(t);
    if (playing >= 0) play(playing);
  }
  function applySpeed(nextSpeed: number) {
    const wasPlaying = playing;
    pause();
    deck!.speed = nextSpeed;
    setSpeedVal(nextSpeed);
    if (wasPlaying >= 0) play(wasPlaying);
  }
  async function answer(guess: string) {
    if (busy || (guess !== "study" && trial?.heard.length !== 3)) return;
    wait(true);
    say("");
    pause();
    try {
      set(await request<Trial>("daily/" + id, "POST", { guess }));
    } catch (err) {
      if (err instanceof Error && err.message === "conflict") {
        say("Lượt này đã được trả lời ở tab khác. Đang đọc kết quả.");
        try {
          set(await request<Trial>("daily/" + id, "POST"));
          say("Đã mở kết quả lưu ở tab khác.");
        } catch {
          say("Tải lại để mở kết quả ở tab khác.");
        }
      } else say("Chưa lưu được. Chọn lại để thử hoặc tải lại để kiểm tra.");
    } finally {
      wait(false);
    }
  }
  const done = !!trial.answer,
    study = trial.guess === "study",
    correct = trial.guess === trial.answer;
  const due = data.lessons.find((l) => l.due);
  const clap = trial.clap;
  const missing = sources.filter((n) => !trial.heard.includes(n));
  const accuracyPct = trial.total ? Math.round((trial.correct / trial.total) * 100) : 0;
  const accuracyExact = trial.total ? ((trial.correct / trial.total) * 100).toFixed(1) + "%" : "—";
  const litLeds = trial.total ? Math.max(1, Math.round((trial.correct / trial.total) * 24)) : 0;
  const loopLeftPct = bounds[0] * 25;
  const loopWidthPct = Math.max(4, (bounds[1] - bounds[0]) * 25);

  return (
    <>
      <div className="daily studioPracticeLab">
        <section className="wave studioCard studioCardHarmony">
          <div className="studioCardHead">
            <div className="studioCardTitleRow">
              <span className="domainPill harmony" aria-hidden="true">
                ABX LAB
              </span>
              <h2>Nhận biết thay đổi EQ · ABX</h2>
            </div>
            <div className="strip limits abxMetaControls">
              {bounds.map((v, i) => (
                <label key={i} className="studioMetricBox">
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
                      if (i) deck.right = n;
                      else deck.left = n;
                      range([deck.left, deck.right]);
                      move(deck.left);
                    }}
                  />
                </label>
              ))}
              <small
                className="rmsPillBadge"
                tabIndex={0}
                title="Hai bản có cùng mức năng lượng trung bình"
                aria-label="RMS · Hai bản có cùng mức năng lượng trung bình"
              >
                Cân mức RMS
              </small>
              <Link className="ownSource" to="/studio/compare">
                Dùng tệp của tôi →
              </Link>
            </div>
          </div>

          <div className="monitor proWaveMonitor">
            <div className="waves proDualWaves">
              {waves.map((w, i) => (
                <div key={i} className={"proWaveLane " + (i ? "trackB" : "trackA")}>
                  <div className="waveLaneHead" aria-hidden="true">
                    <strong>
                      <span className={"laneTag " + (i ? "b" : "a")}>
                        {i ? "B" : "A"}
                      </span>
                      {i === 0
                        ? "Source A · Bản gốc"
                        : done
                          ? "Source B · −6 dB @ 2.5 kHz Cut"
                          : "Source B · Bản chỉnh EQ"}
                    </strong>
                    {loop && (
                      <span className="loopBadge">
                        LOOP {bounds[0].toFixed(1)}s–{bounds[1].toFixed(1)}s
                      </span>
                    )}
                  </div>
                  <div className="waveCanvasFrame">
                    {loop && (
                      <span
                        className={"loopTint " + (i ? "violetTint" : "cyanTint")}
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
                        stroke="rgba(255,255,255,0.1)"
                        strokeWidth="0.6"
                      />
                      <path
                        d={w}
                        stroke={i ? "#c084fc" : "#38bdf8"}
                        strokeWidth="1.15"
                      />
                    </svg>
                  </div>
                </div>
              ))}
              <div className="proWaveTicks" aria-hidden="true">
                {TIME_TICKS.map((lbl) => (
                  <span key={lbl}>{lbl}</span>
                ))}
              </div>
              <i className="inMark" style={{ left: bounds[0] * 25 + "%" }} />
              <i
                className="outMark"
                style={{ right: (4 - bounds[1]) * 25 + "%" }}
              />
              <div className="needle" ref={line} />
            </div>

            <div className="strip transport proTransportStrip">
              <output ref={clock}>0.00 / 4 s</output>
              <button aria-label="Về đầu đoạn" onClick={() => move(deck.left)}>
                <SkipBack />
              </button>
              <button
                aria-label="Lùi nửa giây"
                onClick={() => move(Math.max(deck.left, deck.position() - 0.5))}
              >
                <Rewind />
              </button>
              <button
                className="cta"
                aria-label={playing >= 0 ? "Tạm dừng" : "Phát mẫu"}
                onClick={() => (playing >= 0 ? pause() : play(deck.selected))}
              >
                {playing >= 0 ? <Pause /> : <Play />}
              </button>
              <button
                aria-label="Tiến nửa giây"
                onClick={() =>
                  move(Math.min(deck.right - 0.01, deck.position() + 0.5))
                }
              >
                <FastForward />
              </button>
              <button
                aria-label="Lặp đoạn"
                aria-pressed={loop}
                onClick={() => {
                  paint(deck.setLoop(!loop));
                  repeat(!loop);
                  if (playing >= 0) play(playing);
                }}
              >
                <Repeat2 />
              </button>

              <input
                ref={seek}
                className="studioScrubber"
                aria-label="Tua"
                type="range"
                min={0}
                max={4}
                step={0.01}
                defaultValue={0}
                onChange={(e) =>
                  move(Math.max(deck.left, Math.min(deck.right, +e.target.value)))
                }
              />

              <div className="speedPillSeg" aria-hidden="true">
                {[0.75, 1, 1.25].map((v) => (
                  <span
                    key={v}
                    className={speedVal === v ? "activeSpeed" : ""}
                    onClick={() => applySpeed(v)}
                  >
                    {v}x
                  </span>
                ))}
              </div>
              <select
                title="Thay tốc độ sẽ đổi cả cao độ"
                className="srOnlySelect"
                aria-label="Tốc độ phát"
                value={String(speedVal)}
                onChange={(e) => applySpeed(Number(e.target.value))}
              >
                {[0.75, 1, 1.25].map((v) => (
                  <option key={v} value={v}>
                    {v}×
                  </option>
                ))}
              </select>
              <Volume2 className="volGlyph" />
              <input
                className="studioFader volMiniFader"
                aria-label="Âm lượng"
                type="range"
                value={volPct}
                style={{ "--fill": `${volPct}%` } as React.CSSProperties}
                onChange={(e) => {
                  const v = +e.target.value;
                  setVolPct(v);
                  deck.volume(v / 100);
                }}
              />
            </div>
          </div>

          <div className="sources proSourceRow">
            {["A", "B", "X"].map((n, i) => (
              <button
                key={n}
                className={"proSourceBtn src" + n}
                aria-label={"Nghe " + n}
                aria-pressed={playing === i}
                onClick={() => play(i)}
              >
                <span className="sourceKeyCap" aria-hidden="true">
                  {n}
                </span>
                <span className="sourceTextCol">
                  <strong>
                    {trial.heard.includes(n) ? "✓ " : ""}Nghe {n}
                  </strong>
                  <small>
                    {["Bản gốc · 0 dB", "Bản chỉnh EQ", "Nguồn ẩn (ABX)"][i]}
                  </small>
                </span>
              </button>
            ))}
          </div>

          <div className={"strip answers proAnswersRow" + (done ? " isDone" : "")}>
            {done ? (
              <>
                <b>
                  {study ? "Tự học" : correct ? "Chính xác" : "Chưa đúng"} · X
                  là {trial.answer}
                </b>
                <button className="cta" onClick={newRound}>
                  Lượt mới
                </button>
              </>
            ) : (
              <>
                {["A", "B"].map((n) => (
                  <button
                    key={n}
                    className={"proChoiceBtn choice" + n}
                    disabled={busy || missing.length > 0}
                    onClick={() => answer(n)}
                  >
                    X giống {n}
                  </button>
                ))}
                <div className="abxFooterRow">
                  <div className="listenHint" role="status">
                    Nghe A, B rồi nghe X.{" "}
                    <span>
                      Đã phát {trial.heard.length}/3 ·{" "}
                      {missing.length ? "Còn " + missing.join(", ") : "Đủ lượt"}
                    </span>
                  </div>
                  <button
                    className="studyRevealBtn"
                    disabled={busy}
                    onClick={() => answer("study")}
                  >
                    Xem lời giải
                  </button>
                </div>
              </>
            )}
          </div>
          {error && (
            <p role="alert">
              {error}
              {retries.current.size > 0 && (
                <button onClick={() => retries.current.forEach((fn) => fn())}>
                  Thử lại
                </button>
              )}
            </p>
          )}
        </section>

        <section className="coach studioCard studioCardMix">
          <div className="studioCardHead">
            <div className="studioCardTitleRow">
              <span className="domainPill mix" aria-hidden="true">
                COACH
              </span>
              <h2>AI Mentor</h2>
            </div>
            <button
              className="askEar"
              aria-expanded={asking}
              onClick={() => {
                ask(!asking);
                if (!asking)
                  requestAnimationFrame(() =>
                    document
                      .querySelector<HTMLInputElement>(".mixCoach form input")
                      ?.focus(),
                  );
              }}
            >
              Hỏi về bài này
            </button>
          </div>

          <div className="mentorArtFrame" aria-hidden="true">
            <svg viewBox="0 0 240 84">
              <defs>
                <linearGradient id="proMentorWave" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#06b6d4" stopOpacity="0.1" />
                  <stop offset="30%" stopColor="#38bdf8" stopOpacity="0.82" />
                  <stop offset="52%" stopColor="#c084fc" stopOpacity="0.98" />
                  <stop offset="74%" stopColor="#ec4899" stopOpacity="0.82" />
                  <stop offset="100%" stopColor="#ec4899" stopOpacity="0.1" />
                </linearGradient>
              </defs>
              {[-24, -16, -9, 9, 16, 24].map((amp, i) => (
                <path
                  key={i}
                  d={`M 10 42 C 62 ${42 + amp * 1.1}, 88 ${42 - amp * 1.4}, 120 42 C 152 ${42 + amp * 1.4}, 178 ${42 - amp * 1.1}, 230 42`}
                  fill="none"
                  stroke="url(#proMentorWave)"
                  strokeWidth={Math.abs(amp) < 12 ? "1.35" : "0.85"}
                />
              ))}
              {[-18, -12, -6, 0, 6, 12, 18].map((dx, idx) => {
                const h = 26 - Math.abs(dx) * 0.9;
                return (
                  <line
                    key={idx}
                    x1={120 + dx}
                    y1={42 - h / 2}
                    x2={120 + dx}
                    y2={42 + h / 2}
                    stroke={dx === 0 ? "#f472b6" : "#38bdf8"}
                    strokeWidth={dx === 0 ? "2.4" : "1.6"}
                    strokeLinecap="round"
                  />
                );
              })}
            </svg>
          </div>

          <div className="mentorBadgeRow">
            <span className="mentorAdvicePill" aria-hidden="true">
              GỢI Ý NGHE · 2.5 kHz
            </span>
            <button
              className="replayXPill"
              onClick={() => {
                pause();
                deck.offset = deck.left;
                play(2);
              }}
            >
              Nghe lại X
            </button>
          </div>

          <p>
            {done
              ? (study
                  ? "Tự học. "
                  : correct
                    ? "Đúng trên mẫu này. "
                    : "Thử so lại. ") +
                "B cắt 6 dB ở 2,5 kHz (Q 1) trước cân mức. So X với " +
                trial.answer +
                "."
              : "Tập trung dải 2.5 kHz ở tiếng vỗ tay giây 0,5: so độ sáng (presence) của A và B với X."}
          </p>

          <div className="mentorTelemetryGrid" aria-hidden="true">
            <div className="mentorTeleChip">
              <span>Dải nghe</span>
              <strong>2.5 kHz</strong>
            </div>
            <div className="mentorTeleChip">
              <span>Cân mức</span>
              <strong>0.0 dB RMS</strong>
            </div>
            <div className="mentorTeleChip">
              <span>Tiến độ</span>
              <strong>{trial.heard.length}/3 nguồn</strong>
            </div>
          </div>
        </section>

        <DailyEqualizer deck={deck} trial={trial} play={play} />
        <DailyDrums key={id} deck={deck} pause={pause} />

        <section className="master studioCard studioCardSafe">
          <div className="masterHeadRow">
            <div>
              <h2>Độ chuẩn đôi tai</h2>
              <small>EQ · Mẫu này · Từ đầu</small>
            </div>
            <strong className="masterBigPct" aria-hidden="true">
              {accuracyPct}%
            </strong>
          </div>

          <div className="led24Meter" aria-hidden="true">
            {Array.from({ length: 24 }, (_, idx) => (
              <span
                key={idx}
                className={
                  "led24Seg" +
                  (idx < litLeds
                    ? idx >= 18
                      ? " lit top"
                      : idx >= 11
                        ? " lit mid"
                        : " lit"
                    : "")
                }
              />
            ))}
          </div>
          <progress
            className="srOnlyProgress"
            aria-label="Lượt đúng trên tổng lượt EQ"
            value={trial.correct}
            max={trial.total || 1}
          />

          <div className="masterStatRow">
            <p>
              {trial.total
                ? trial.correct + "/" + trial.total + " lượt đúng"
                : "Chưa có lượt chấm"}
            </p>
            <strong className="abxExactVal" aria-hidden="true">
              {accuracyExact}
            </strong>
          </div>

          <div className="masterFooterRow">
            <small>
              {restored && !done && missing.length > 0 && (
                <span>Nghe lại nguồn chưa đủ 0,5s. </span>
              )}
              {trial.legacy > 0 && (
                <span>{trial.legacy} lượt cũ chưa xác minh. </span>
              )}
              {trial.total < 3
                ? "Cần thêm lượt luyện với X."
                : "Chỉ áp dụng cho mẫu này."}
            </small>
            <Link to="/progress">
              {data.rewards.achievements.length || "Xem"} huy hiệu →
            </Link>
          </div>
        </section>

        <section className="quests studioCard studioCardRhythm" aria-live="polite">
          <div className="studioCardHead">
            <div className="studioCardTitleRow">
              <span className="domainPill rhythm" aria-hidden="true">
                DAILY
              </span>
              <h2>NHIỆM VỤ HÀNG NGÀY</h2>
            </div>
          </div>
          <a
            href="#daily"
            className={trial.today >= 3 ? "questDone" : ""}
            aria-current={
              nextAction({
                ...data,
                rewards: {
                  ...data.rewards,
                  eq_today: trial.today,
                  clap_today: clap,
                },
              }).kind === "listen"
                ? "step"
                : undefined
            }
            onClick={async (e) => {
              e.preventDefault();
              if (busy) return;
              wait(true);
              try {
                const fresh = await request<Trial>("daily/" + id, "POST");
                if (fresh.answer) newRound();
                else
                  document
                    .querySelector<HTMLButtonElement>(".sources button")
                    ?.focus();
              } catch {
                say("Chưa mở được lượt. Hãy thử lại.");
              } finally {
                wait(false);
              }
            }}
          >
            <span
              className={"questCheckBadge" + (trial.today >= 3 ? " checked" : "")}
              aria-hidden="true"
            >
              {trial.today >= 3 ? "✓" : ""}
            </span>
            <span className="questLabel">
              {trial.today >= 3 ? "✓ " : ""}Luyện ABX
            </span>
            <b>{Math.min(3, trial.today)}/3 · +50 XP</b>
          </a>
          <progress
            className="srOnlyProgress"
            aria-label="Lượt luyện ABX hôm nay"
            max={3}
            value={trial.today}
          />
          <Link to="/practice/clap" className={clap ? "questDone" : ""}>
            <span
              className={"questCheckBadge" + (clap ? " checked" : "")}
              aria-hidden="true"
            >
              {clap ? "✓" : ""}
            </span>
            <span className="questLabel">
              {clap ? "✓ " : ""}Sửa đúng clap
            </span>
            <b>{+clap}/1 · +30 XP</b>
          </Link>
          {clap && trial.today >= 3 && (
            <Link to="/today" className="questDone">
              <span className="questCheckBadge checked" aria-hidden="true">
                ✓
              </span>
              <span className="questLabel">
                ✓ Đủ hai nhiệm vụ · Kết thúc phiên
              </span>
            </Link>
          )}
          {due && (
            <Link to={"/learn/" + due.id}>
              <span className="questCheckBadge" aria-hidden="true" />
              <span className="questLabel">Ôn · {due.title}</span>
              <b>0/1 · +25 XP</b>
            </Link>
          )}
        </section>

        <footer className="weekPanel">
          <h2>
            <ChartNoAxesColumn />
            Tuần này
          </h2>
          <Link to="/progress/calendar">
            <AudioLines />
            {data.minutes} phút đã ghi · Xem lịch →
          </Link>
        </footer>
      </div>
      {asking && (
        <aside>
          {done && (
            <p>
              {study
                ? "Lượt tự học"
                : correct
                  ? "Bạn chọn đúng mẫu này"
                  : "Hãy thử lại"}{" "}
              · X giống {trial.answer}. So lại độ sáng trước khi đổi mẫu.
            </p>
          )}
          <MixCoach ear key={id} />
          <button
            onClick={() => {
              ask(false);
              document.querySelector<HTMLButtonElement>(".askEar")?.focus();
            }}
          >
            Về bài nghe
          </button>
        </aside>
      )}
    </>
  );
}
