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
  Music2,
  ChartNoAxesColumn,
  AudioLines,
  SlidersHorizontal,
  Grid3X3,
  Medal,
  ListChecks,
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

function wave(clip: AudioBuffer, scale: number) {
  const d = clip.getChannelData(0);
  return Array.from({ length: 480 }, (_, i) => {
    const slice = d.subarray((i * d.length) / 480, ((i + 1) * d.length) / 480);
    const peak = Math.max(...slice, -Math.min(...slice)) * scale;
    return "M" + i + " " + (28 - peak) + "v" + 2 * peak;
  }).join("");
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
      <h2>
        <Grid3X3 />
        Drum Pad{" "}
        <KitPicker deck={deck} pause={pause} active={kit} apply={setKit} />
        <Link to="/studio">16 bước →</Link>
      </h2>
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
            <small>{keys[i].toUpperCase()}</small>
            {i === 5 ? variants.accent[kits[kit][5]] : n}
          </button>
        ))}
      </div>
      <div className="strip">
        <label>
          BPM{" "}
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
        <label>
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
      </div>
      <div className="strip">
        <button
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
  return (
    <section className="eq">
      <h2>
        <SlidersHorizontal />
        EQ Analyzer <small>Hz · thang log</small>
      </h2>
      <small>
        {open
          ? "EQ (dB) · phổ A toàn mẫu (dBFS)"
          : "Phổ A toàn mẫu · đỉnh từng dải (dBFS)"}
      </small>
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
        <path
          fill="#88bdcb30"
          stroke="var(--a)"
          d={
            "M0 100 " +
            trial.spectrum
              .map(
                (v, i) =>
                  "L" + (i * 320) / 95 + " " + clamp((-v * 100) / 90, 0, 100),
              )
              .join(" ") +
            " L320 100"
          }
        />
        <g fill="var(--sub)" fontSize="10">
          <text x="3" y="11">
            0
          </text>
          <text x="3" y="96">
            −90
          </text>
          {open && (
            <>
              <text x="317" y="11" textAnchor="end">
                +12
              </text>
              <text x="317" y="96" textAnchor="end">
                −12
              </text>
            </>
          )}
        </g>
        {open && (
          <>
            <polyline
              fill="none"
              stroke="var(--lav)"
              strokeWidth="2"
              points={curve
                .map((v, i) => i * 2 + "," + (50 - (v * 50) / 12))
                .join(" ")}
            />
            <circle
              cx={(320 * Math.log(band.hz / 20)) / Math.log(deck.nyquist / 20)}
              cy={50 - (band.db * 50) / 12}
              r="5"
              fill="var(--peach)"
            >
              <title>
                {band.hz} Hz · {band.db} dB · Q {band.q}
              </title>
            </circle>
          </>
        )}
      </svg>
      <div className="ticks logTicks">
        20 Hz
        {[100, 500, 2000].map((hz) => (
          <span
            key={hz}
            style={{
              left:
                (100 * Math.log(hz / 20)) / Math.log(deck.nyquist / 20) + "%",
            }}
          >
            {hz === 2000 ? "2k" : hz}
          </span>
        ))}
        <em>{deck.nyquist.toLocaleString("vi-VN")} Hz</em>
      </div>
      <div className="strip">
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
      </div>
      {open ? (
        <div className="strip">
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
          <small>
            Q càng cao, dải tác động càng hẹp. Thử Q 1 rồi Q 4. Bypass phát A
            gốc.
          </small>
        </div>
      ) : (
        <small>Khóa EQ để giữ bí mật X đến khi trả lời.</small>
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
    [bounds, range] = useState([0, 4]);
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
          show(pair.map((clip) => wave(clip, 26 / (peak || 1))));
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
  return (
    <>
      <div className="daily">
        <section className="wave">
          <h2>
            <Music2 />
            Nhận biết thay đổi EQ · ABX <small>0,5 giây mỗi bản</small>
          </h2>
          <div className="monitor">
            <div
              className="waves"
              style={{
                backgroundImage:
                  "linear-gradient(to right, #080d1999 " +
                  bounds[0] * 25 +
                  "%, transparent " +
                  bounds[0] * 25 +
                  "% " +
                  bounds[1] * 25 +
                  "%, #080d1999 " +
                  bounds[1] * 25 +
                  "%), repeating-linear-gradient(90deg,#7687aa29 0 1px,transparent 1px 6.25%)",
              }}
            >
              {waves.map((w, i) => (
                <div key={i}>
                  <b>{"AB"[i]}</b>
                  <svg viewBox="0 0 480 56" preserveAspectRatio="none">
                    <path
                      d={w}
                      stroke={i ? "var(--lav)" : "var(--a)"}
                      strokeWidth=".8"
                    />
                  </svg>
                </div>
              ))}
              <i className="inMark" style={{ left: bounds[0] * 25 + "%" }} />
              <i
                className="outMark"
                style={{ right: (4 - bounds[1]) * 25 + "%" }}
              />
              <div className="needle" ref={line} />
            </div>
            <input
              ref={seek}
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
            <div className="ticks timeScale">
              0 s<span>1</span>
              <span>2</span>
              <span>3</span>4 s
            </div>
            <div className="strip transport">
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
              </button>{" "}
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
              <select
                title="Thay tốc độ sẽ đổi cả cao độ"
                aria-label="Tốc độ phát"
                defaultValue="1"
                onChange={(e) => {
                  pause();
                  deck.speed = Number(e.target.value);
                  if (playing >= 0) play(playing);
                }}
              >
                {[0.75, 1, 1.25].map((v) => (
                  <option key={v} value={v}>
                    {v}×
                  </option>
                ))}
              </select>
              <Volume2 />
              <input
                aria-label="Âm lượng"
                type="range"
                defaultValue={64}
                onChange={(e) => deck.volume(+e.target.value / 100)}
              />
            </div>
          </div>
          {!done && (
            <div className="listenHint" role="status">
              Nghe A và B, rồi nghe X. Chọn bản giống X.{" "}
              <span>
                Đã phát {trial.heard.length}/3 ·{" "}
                {missing.length ? "Còn " + missing.join(", ") : "Đủ lượt"}
              </span>
            </div>
          )}
          <div className="sources">
            {" "}
            {["A", "B", "X"].map((n, i) => (
              <button
                key={n}
                aria-label={"Nghe " + n}
                aria-pressed={playing === i}
                onClick={() => play(i)}
              >
                {trial.heard.includes(n) ? "✓ " : ""}Nghe {n}{" "}
                <small>{["Bản gốc", "Bản chỉnh EQ", "Bản bí mật"][i]}</small>
              </button>
            ))}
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
          <div className="strip answers">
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
                <small>Xem lời giải sẽ không tính lượt</small>
                {["A", "B"].map((n) => (
                  <button
                    key={n}
                    disabled={busy || missing.length > 0}
                    onClick={() => answer(n)}
                  >
                    X giống {n}
                  </button>
                ))}
                <button disabled={busy} onClick={() => answer("study")}>
                  Xem lời giải
                </button>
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
        <section className="coach">
          <h2>
            <svg className="robot" viewBox="0 0 80 68" aria-hidden="true">
              <defs>
                <linearGradient id="visor" x2="0.7" y2="1">
                  <stop stopColor="#e4ffff" />
                  <stop offset=".34" stopColor="#82e4ff" />
                  <stop offset=".67" stopColor="#aba5ff" />
                  <stop offset="1" stopColor="#eda6ff" />
                </linearGradient>
              </defs>
              <path
                d="M40 16V6M12 35Q12 10 40 10T68 35"
                stroke="url(#visor)"
                fill="none"
                strokeWidth="3"
              />
              <circle cx="40" cy="5" r="4" fill="var(--lav)" />
              <rect
                x="5"
                y="30"
                width="70"
                height="18"
                rx="7"
                fill="url(#visor)"
              />
              <rect
                x="13"
                y="16"
                width="54"
                height="46"
                rx="19"
                fill="url(#visor)"
              />
              <rect
                x="19"
                y="23"
                width="42"
                height="30"
                rx="13"
                fill="#0d1c39"
                stroke="#d1efff"
                strokeWidth="1.2"
              />
              <path
                d="M30 34v5m20-5v5m-14 4q4 4 8 0"
                stroke="#9ce1eb"
                strokeLinecap="round"
                strokeWidth="3"
                fill="none"
              />
            </svg>
            AI Coach
          </h2>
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
              : "Nghe tiếng vỗ tay ở giây 0,5. So độ sáng của A và B với X."}
          </p>
          <button
            onClick={() => {
              pause();
              deck.offset = deck.left;
              play(2);
            }}
          >
            Nghe lại X
          </button>
        </section>
        <Equalizer deck={deck} trial={trial} play={play} />
        <Drums key={id} deck={deck} pause={pause} />
        <section className="master">
          <h2>
            <Medal />
            Skill Mastery
          </h2>
          <b>EQ · Mẫu này · Từ đầu</b>
          <progress
            aria-label="Lượt đúng trên tổng lượt EQ"
            value={trial.correct}
            max={trial.total || 1}
          />
          <p>
            {trial.total
              ? trial.correct + "/" + trial.total + " lượt đúng"
              : "Chưa có lượt chấm"}
          </p>
          <small>
            {restored && !done && missing.length > 0 && (
              <span>Nghe lại nguồn chưa đủ 0,5 giây. </span>
            )}
            {trial.legacy > 0 && (
              <span>{trial.legacy} lượt cũ chưa xác minh. </span>
            )}
            {trial.total < 3
              ? "Cần thêm lượt luyện. Thử lại với X."
              : "Kết quả chỉ áp dụng cho mẫu này. Thử lại với tệp khác để kiểm tra."}
          </small>
          <Link to="/progress">
            {data.rewards.achievements.length || "Xem"} huy hiệu →
          </Link>
        </section>
        <section className="quests" aria-live="polite">
          <h2>
            <ListChecks />
            Daily Quests
          </h2>
          <a
            href="#daily"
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
            {trial.today >= 3 ? "✓ " : ""}Luyện ABX{" "}
            <b>{Math.min(3, trial.today)}/3</b>
          </a>
          <progress
            aria-label="Lượt luyện ABX hôm nay"
            max={3}
            value={trial.today}
          />
          <Link to="/practice/clap">
            {clap ? "✓ " : ""}Sửa đúng clap <b>{+clap}/1</b>
          </Link>
          {clap && trial.today >= 3 && (
            <Link to="/today">✓ Đủ hai nhiệm vụ · Kết thúc phiên</Link>
          )}
          {due && (
            <Link to={"/learn/" + due.id}>
              Ôn · {due.title} <b>0/1</b>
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
