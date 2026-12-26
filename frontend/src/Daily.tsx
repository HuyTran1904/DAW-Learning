import { useLayoutEffect, useEffect, useRef, useState } from "react";
import { claimPlayback, observePlayback } from "./playbackFocus";
import { KitPicker } from "./KitPicker";
import { variants, kits } from "./drums10";
import { nextAction } from "./plan";
import { MixCoach } from "./MixCoach";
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
import { Deck, initial, keys, pads, type Band } from "./deck";
import type { Library, DailyTrial as Trial } from "./models";
import { request } from "./http";
import "./daily.css";
import "./console.css";

const WAVE_BARS = 240;
const TIME_TICKS = ["0.00s", "0.50s", "1.00s", "1.50s", "2.00s", "2.50s", "3.00s", "3.50s", "4.00s"];
const PAD_CODES = ["A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4", "B5", "B6"];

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

function smoothSpectrumPath(points: readonly [number, number][]): string {
  if (!points.length) return "";
  if (points.length === 1) return `M${points[0][0].toFixed(1)} ${points[0][1].toFixed(1)}`;
  let d = `M${points[0][0].toFixed(1)} ${points[0][1].toFixed(1)}`;
  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[Math.max(0, i - 1)];
    const p1 = points[i];
    const p2 = points[i + 1];
    const p3 = points[Math.min(points.length - 1, i + 2)];
    const cp1x = p1[0] + (p2[0] - p0[0]) / 6;
    const cp1y = Math.max(2, Math.min(98, p1[1] + (p2[1] - p0[1]) / 6));
    const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
    const cp2y = Math.max(2, Math.min(98, p2[1] - (p3[1] - p1[1]) / 6));
    d += ` C${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d;
}

function classifyBandName(hz: number): string {
  if (hz < 60) return "Sub";
  if (hz < 250) return "Bass";
  if (hz < 600) return "Low-Mid";
  if (hz < 4500) return "High-Mid";
  return "Air";
}

function Drums({ deck, pause }: { deck: Deck; pause: () => void }) {
  const [kit, setKit] = useState(deck.kit);
  const [beat, run] = useState(false),
    [tempo, bpm] = useState(deck.rate),
    [swing, set] = useState(deck.swing);
  const frame = useRef(0);
  function light() {
    cancelAnimationFrame(frame.current);
    const { mask, pending } = deck.padLights();
    root.current
      ?.querySelectorAll("button")
      .forEach((b, i) =>
        b.toggleAttribute("data-playing", !!(mask & (1 << i))),
      );
    if (pending) frame.current = requestAnimationFrame(light);
  }
  const tap = useRef(0),
    root = useRef<HTMLDivElement>(null);
  function rate(n: number) {
    deck.rate = Math.min(220, Math.max(40, n));
    bpm(deck.rate);
  }
  useLayoutEffect(() => {
    function press(e: KeyboardEvent) {
      if (document.querySelector("dialog[open]")) return;
      if (
        e.shiftKey ||
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        e.repeat ||
        (e.target as HTMLElement).matches(
          "input,textarea,select,[contenteditable]",
        )
      )
        return;
      const i = keys.indexOf(e.key.toLowerCase());
      if (e.key.length === 1 && i >= 0) {
        const button = root.current?.querySelectorAll("button")[i];
        button?.setAttribute("data-held", "");
        button?.click();
      }
    }
    function release(e: KeyboardEvent) {
      const i = keys.indexOf(e.key.toLowerCase());
      root.current?.querySelectorAll("button")[i]?.removeAttribute("data-held");
    }
    function reset() {
      cancelAnimationFrame(frame.current);
      root.current?.querySelectorAll("button").forEach((b) => {
        b.removeAttribute("data-playing");
        b.removeAttribute("data-held");
      });
      run(false);
    }
    window.addEventListener("keyup", release);
    window.addEventListener("keydown", press);
    window.addEventListener("deckstop", reset);
    return () => {
      cancelAnimationFrame(frame.current);
      window.removeEventListener("keyup", release);
      window.removeEventListener("keydown", press);
      window.removeEventListener("deckstop", reset);
    };
  }, []);
  return (
    <section className="drums">
      <div className="atelierCardHead">
        <h2>
          Hộp trống 12-Pad · Drum Matrix
          <KitPicker deck={deck} pause={pause} active={kit} apply={setKit} />
          <Link to="/studio">16 bước →</Link>
        </h2>
      </div>
      <div className="strip atelierDrumMetaStrip">
        <label className="inlineMetricInput">
          BPM:
          <input
            aria-label="Tempo"
            type="number"
            min={40}
            max={220}
            key={tempo}
            defaultValue={tempo}
            onBlur={(e) => rate(+e.target.value || 100)}
            onKeyDown={(e) => {
              if (e.key === "Enter") e.currentTarget.blur();
            }}
          />
        </label>
        <label className="inlineMetricInput swingInline">
          Swing {swing}%
          <input
            type="range"
            max={45}
            value={swing}
            onChange={(e) => {
              deck.swing = +e.target.value;
              set(deck.swing);
            }}
          />
        </label>
        <button
          className="drumUtilBtn"
          onClick={() => {
            const now = performance.now();
            if (tap.current && now - tap.current < 1600)
              rate(Math.round(60000 / (now - tap.current)));
            tap.current = now;
          }}
        >
          Tap Tempo
        </button>
        <button
          className="drumUtilBtn"
          aria-pressed={beat}
          onClick={() => {
            pause();
            claimPlayback(deck);
            try {
              if (beat) deck.silence();
              else deck.sequence();
              light();
              run(deck.beat !== undefined);
            } catch {
              deck.error("Kiểm tra thiết bị âm thanh rồi bấm phát lại.");
            }
          }}
        >
          {beat ? "Dừng nhịp" : "Phát nhịp"}
        </button>
      </div>
      <div className="drumMatrixAxisCols" aria-hidden="true">
        {[...keys.slice(0, 6)].map((k, idx) => (
          <span key={k}>KEY {k.toUpperCase()}/{keys[idx + 6].toUpperCase()}</span>
        ))}
      </div>
      <div ref={root} className="pads">
        {pads.map((n, i) => (
          <button
            key={n}
            aria-keyshortcuts={keys[i]}
            onClick={() => {
              pause();
              if (deck.beat !== undefined) deck.silence();
              run(false);
              claimPlayback(deck);
              deck.hit(i, undefined, deck.kit, true);
              light();
            }}
          >
            <strong className="padCode" aria-hidden="true">
              {PAD_CODES[i]} · {keys[i].toUpperCase()}
            </strong>
            <span className="padName">{i === 5 ? variants.accent[kits[kit][5]] : n}</span>
            <span
              className={"padLedBar" + (i < 2 || i === 6 ? " warmLed" : "")}
              aria-hidden="true"
            />
          </button>
        ))}
      </div>
    </section>
  );
}

function Equalizer({
  deck,
  trial,
  play,
}: {
  deck: Deck;
  trial: Trial;
  play: (i: number) => void;
}) {
  const [band, set] = useState(initial),
    [curve, draw] = useState<number[]>([]),
    undo = useRef<Band[]>([]);
  const open = !!trial.answer;
  useEffect(() => {
    draw(deck.band(band));
  }, [deck, band]);
  function apply(b: Band, remember = true) {
    if (remember) undo.current.push(band);
    set(b);
  }
  const clamp = (n: number, min: number, max: number) =>
    Math.min(max, Math.max(min, n));
  function drag(e: React.PointerEvent<SVGSVGElement>) {
    if (!open || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const r = e.currentTarget.getBoundingClientRect();
    apply(
      {
        ...band,
        hz: Math.round(
          20 *
            Math.pow(
              deck.nyquist / 20,
              clamp((e.clientX - r.left) / r.width, 0, 1),
            ),
        ),
        db:
          Math.round(
            clamp(12 - (24 * (e.clientY - r.top)) / r.height, -12, 12) * 10,
          ) / 10,
      },
      false,
    );
  }

  // Smooth decimated spectrum curve (24 anchor points across 0..320)
  const stride = Math.max(1, Math.floor(trial.spectrum.length / 24));
  const sampled: [number, number][] = [];
  for (let i = 0; i < trial.spectrum.length; i += stride) {
    const end = Math.min(trial.spectrum.length, i + stride);
    let avg = 0;
    for (let j = i; j < end; j++) avg += trial.spectrum[j];
    avg /= end - i;
    const x = (i / Math.max(1, trial.spectrum.length - 1)) * 320;
    const y = clamp((-avg * 100) / 90, 8, 94);
    sampled.push([x, y]);
  }
  if (sampled.length && sampled[sampled.length - 1][0] < 319) {
    const lastV = trial.spectrum[trial.spectrum.length - 1] ?? -60;
    sampled.push([320, clamp((-lastV * 100) / 90, 8, 94)]);
  }
  const smoothLine = smoothSpectrumPath(sampled);
  const smoothArea = smoothLine ? `${smoothLine} L320 100 L0 100 Z` : "";
  const nodeX = (320 * Math.log(band.hz / 20)) / Math.log(deck.nyquist / 20);
  const nodeY = 50 - (band.db * 50) / 12;

  return (
    <section className="eq">
      <div className="atelierCardHead">
        <h2>Phân tích phổ tần · Spectrum Analyzer</h2>
        <small>
          {open
            ? "Logarithmic Real-Time FFT · Đã mở EQ tương tác"
            : "Logarithmic Real-Time FFT (20Hz – 20kHz) · Khóa EQ khi thi"}
        </small>
      </div>
      <div className="atelierEqTelemetry">
        <div className="strip eqCompactInputs">
          {(["hz", "db", "q"] as const).map((k, i) => (
            <label key={k}>
              {["Hz", "dB", "Q"][i]}
              <input
                disabled={!open}
                type="number"
                min={[20, -12, 0.1][i]}
                max={[deck.nyquist, 12, 12][i]}
                step={i ? 0.1 : 1}
                key={String(open) + band[k]}
                defaultValue={open ? band[k] : ""}
                placeholder={["2500", "0.0", "1.0"][i]}
                onKeyDown={(e) => {
                  if (e.key === "Enter") e.currentTarget.blur();
                }}
                onBlur={(e) => {
                  if (e.target.validity.valid && e.target.value)
                    apply({ ...band, [k]: +e.target.value });
                  else e.target.value = String(band[k]);
                }}
              />
            </label>
          ))}
          <span className="eqBandReadout" aria-hidden="true">
            Band: <b>{open ? classifyBandName(band.hz) : "Ẩn (ABX)"}</b>
          </span>
        </div>
      </div>
      <svg
        aria-label="Phổ tần số của A"
        viewBox="0 0 320 100"
        preserveAspectRatio="none"
        style={{ touchAction: open ? "none" : "auto" }}
        onPointerDown={(e) => {
          if (open) {
            undo.current.push(band);
            e.currentTarget.setPointerCapture(e.pointerId);
            drag(e);
          }
        }}
        onPointerMove={drag}
      >
        <defs>
          <linearGradient id="atelierDailyEqFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#e8cb99" stopOpacity="0.34" />
            <stop offset="70%" stopColor="#d6b27c" stopOpacity="0.09" />
            <stop offset="100%" stopColor="#d6b27c" stopOpacity="0" />
          </linearGradient>
        </defs>
        {smoothArea && <path fill="url(#atelierDailyEqFill)" stroke="none" d={smoothArea} />}
        {smoothLine && (
          <path
            fill="none"
            stroke="#e3c088"
            strokeWidth="1.6"
            d={smoothLine}
          />
        )}
        <g fill="#7c7d88" fontSize="8.5">
          <text x="316" y="12" textAnchor="end">0</text>
          <text x="316" y="38" textAnchor="end">-20</text>
          <text x="316" y="66" textAnchor="end">-40</text>
          <text x="316" y="95" textAnchor="end">-60</text>
        </g>
        {open && (
          <>
            <polyline
              fill="none"
              stroke="#f6e4c4"
              strokeWidth="1.8"
              points={curve
                .map((v, i) => i * 2 + "," + (50 - (v * 50) / 12))
                .join(" ")}
            />
            <line
              x1={nodeX}
              x2={nodeX}
              y1={nodeY}
              y2={100}
              stroke="rgba(232, 203, 153, 0.55)"
              strokeWidth="1"
            />
            <circle
              cx={nodeX}
              cy={nodeY}
              r="4.6"
              fill="#f6e4c4"
              stroke="#12100c"
              strokeWidth="1.2"
            >
              <title>
                {band.hz} Hz · {band.db} dB · Q {band.q}
              </title>
            </circle>
          </>
        )}
      </svg>
      <div className="ticks atelierFreqScale" aria-hidden="true">
        {["20", "50", "100", "200", "500", "1k", "2k", "5k", "10k", "20kHz"].map((lbl) => (
          <span key={lbl}>{lbl}</span>
        ))}
      </div>
      {open && (
        <div className="strip eqActionBar">
          <button
            aria-pressed={deck.selected === 3 && !!deck.source}
            onClick={() => play(3)}
          >
            Nghe EQ
          </button>
          <button
            aria-pressed={deck.selected === 0 && !!deck.source}
            onClick={() => play(0)}
          >
            Bypass
          </button>
          <button
            disabled={!undo.current.length}
            onClick={() => apply(undo.current.pop()!, false)}
          >
            Hoàn tác
          </button>
          <button onClick={() => apply(initial)}>Đặt lại</button>
        </div>
      )}
    </section>
  );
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
    [speedVal, setSpeedVal] = useState(1);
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
      <div className="daily atelierDailyConsole">
        <section className="wave">
          <div className="atelierWaveHeader">
            <div className="atelierWaveTitleGroup">
              <h2>Nhận biết thay đổi EQ · ABX</h2>
              <small className="atelierWaveSub">
                Thử nghiệm mù ABX · Kiểm tra dải tần Mid-High (0,5 giây mỗi bản)
              </small>
            </div>
            <div className="strip limits">
              {bounds.map((v, i) => (
                <label key={i}>
                  {i ? "Cuối" : "Đầu"} (s)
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

          <div className="monitor atelierDualMonitor">
            <div className="waves atelierSplitWaves">
              {waves.map((w, i) => (
                <div key={i} className={"atelierWaveTrack " + (i ? "trackB" : "trackA")}>
                  <div className="waveTrackHead" aria-hidden="true">
                    <strong>
                      {i === 0
                        ? "Source A (Gốc)"
                        : done
                          ? "Source B (−6 dB @ 2.5 kHz Cut)"
                          : "Source B (Bản chỉnh EQ)"}
                    </strong>
                    {loop && (
                      <span
                        className="loopBracketTag"
                        style={{
                          left: `${loopLeftPct}%`,
                          width: `${loopWidthPct}%`,
                        }}
                      >
                        |--- LOOP ---|
                      </span>
                    )}
                  </div>
                  <div className="waveSvgBox">
                    {loop && (
                      <span
                        className={"loopRegionTint " + (i ? "goldTint" : "silverTint")}
                        style={{
                          left: `${loopLeftPct}%`,
                          width: `${loopWidthPct}%`,
                        }}
                        aria-hidden="true"
                      />
                    )}
                    <svg viewBox="0 0 480 56" preserveAspectRatio="none">
                      <line x1="0" x2="480" y1="28" y2="28" stroke="rgba(255,255,255,0.12)" strokeWidth="0.6" />
                      <path
                        d={w}
                        stroke={i ? "#dfb97c" : "#c8ccd6"}
                        strokeWidth="1.05"
                      />
                    </svg>
                  </div>
                  <div className="waveSubTicks" aria-hidden="true">
                    {TIME_TICKS.map((lbl) => (
                      <span key={lbl}>{lbl}</span>
                    ))}
                  </div>
                </div>
              ))}
              <i className="inMark" style={{ left: bounds[0] * 25 + "%" }} />
              <i
                className="outMark"
                style={{ right: (4 - bounds[1]) * 25 + "%" }}
              />
              <div className="needle" ref={line} />
            </div>

            <div className="strip transport atelierInlineTransport">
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
                className="atelierInlineScrubber"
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
                className="volMiniRange"
                aria-label="Âm lượng"
                type="range"
                defaultValue={64}
                onChange={(e) => deck.volume(+e.target.value / 100)}
              />
            </div>
          </div>

          <div className="sources atelierSourceCards">
            {["A", "B", "X"].map((n, i) => (
              <button
                key={n}
                className={"sourceHardwareCard card" + n}
                aria-label={"Nghe " + n}
                aria-pressed={playing === i}
                onClick={() => play(i)}
              >
                <span className={"sourceEmblem badge" + n} aria-hidden="true">
                  {i === 2 ? "?" : <i className="speakerRing" />}
                </span>
                <span className="sourceTextCol">
                  <strong>
                    {trial.heard.includes(n) ? "✓ " : ""}Nghe {n}
                  </strong>
                  <small>{["Source A · Bản gốc", "Source B · Bản chỉnh EQ", "Source X (Ẩn)"][i]}</small>
                </span>
              </button>
            ))}
          </div>

          <div className={"strip answers atelierAnswersGrid" + (done ? " isDone" : "")}>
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
                    className={"abxChoiceBtn choice" + n}
                    disabled={busy || missing.length > 0}
                    onClick={() => answer(n)}
                  >
                    X giống {n}
                  </button>
                ))}
                <div className="abxFooterRow">
                  <div className="listenHint" role="status">
                    Nghe A và B, rồi nghe X. Chọn bản giống X.{" "}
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

        <section className="coach atelierMentorCard">
          <div className="mentorCardTop">
            <h2>AI Mentor</h2>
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
            <svg className="robot atelierEmblem" viewBox="0 0 240 104">
              <defs>
                <linearGradient id="emblemGold" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#d6b27c" stopOpacity="0.06" />
                  <stop offset="28%" stopColor="#d6b27c" stopOpacity="0.58" />
                  <stop offset="50%" stopColor="#fff0d1" stopOpacity="0.96" />
                  <stop offset="72%" stopColor="#d6b27c" stopOpacity="0.58" />
                  <stop offset="100%" stopColor="#d6b27c" stopOpacity="0.06" />
                </linearGradient>
              </defs>
              {[-30, -21, -13, -6, 6, 13, 21, 30].map((amp, i) => (
                <path
                  key={i}
                  d={`M 12 52 C 62 ${52 + amp * 1.2}, 88 ${52 - amp * 1.55}, 120 52 C 152 ${52 + amp * 1.55}, 178 ${52 - amp * 1.2}, 228 52`}
                  fill="none"
                  stroke="url(#emblemGold)"
                  strokeWidth={Math.abs(amp) < 10 ? "1.1" : "0.75"}
                />
              ))}
              <polygon
                points="120,16 156,52 120,88 84,52"
                fill="none"
                stroke="rgba(214, 178, 124, 0.28)"
                strokeWidth="0.9"
              />
              <circle
                cx="120"
                cy="52"
                r="24"
                fill="rgba(12, 11, 9, 0.65)"
                stroke="rgba(214, 178, 124, 0.42)"
                strokeWidth="0.9"
              />
              {[-18, -14, -10, -6, -3, 0, 3, 6, 10, 14, 18].map((dx, idx) => {
                const h = 28 - Math.abs(dx) * 1.2;
                return (
                  <line
                    key={idx}
                    x1={120 + dx}
                    y1={52 - h / 2}
                    x2={120 + dx}
                    y2={52 + h / 2}
                    stroke={Math.abs(dx) <= 3 ? "#fff2d6" : "#d6b27c"}
                    strokeWidth={dx === 0 ? "2" : "1.35"}
                    strokeLinecap="round"
                  />
                );
              })}
            </svg>
          </div>

          <div className="mentorBadgeRow">
            <span className="mentorAdvicePill" aria-hidden="true">
              AI MENTOR · LỜI KHUYÊN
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
              : "Chú ý dải 2.5 kHz ở tiếng vỗ tay giây 0,5: so độ sáng (presence) và đuôi âm vang của A và B với X."}
          </p>
        </section>

        <Equalizer deck={deck} trial={trial} play={play} />
        <Drums key={id} deck={deck} pause={pause} />

        <section className="master atelierMasteryCard">
          <div className="masterHeadRow">
            <div>
              <h2>Độ chuẩn đôi tai</h2>
              <small className="masterTierSub">EQ · Mẫu này · Từ đầu</small>
            </div>
            <strong className="masterGoldPct" aria-hidden="true">
              {accuracyPct}%
            </strong>
          </div>

          <div className="led24Meter" aria-hidden="true">
            {Array.from({ length: 24 }, (_, idx) => (
              <span
                key={idx}
                className={"led24Seg" + (idx < litLeds ? " lit" : "")}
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

        <section className="quests atelierQuestsCard" aria-live="polite">
          <h2>NHIỆM VỤ HÀNG NGÀY</h2>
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
            <span className={"questCheckBadge" + (trial.today >= 3 ? " checked" : "")} aria-hidden="true">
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
            <span className={"questCheckBadge" + (clap ? " checked" : "")} aria-hidden="true">
              {clap ? "✓" : ""}
            </span>
            <span className="questLabel">
              {clap ? "✓ " : ""}Sửa đúng clap
            </span>
            <b>{+clap}/1 · +30 XP</b>
          </Link>
          {clap && trial.today >= 3 && (
            <Link to="/today" className="questDone">
              <span className="questCheckBadge checked" aria-hidden="true">✓</span>
              <span className="questLabel">✓ Đủ hai nhiệm vụ · Kết thúc phiên</span>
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
