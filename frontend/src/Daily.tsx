import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  Headphones,
  AudioLines,
  SlidersHorizontal,
  Grid3X3,
  Medal,
  ListChecks,
  Pause,
  Play,
  Repeat2,
} from "lucide-react";
import { Deck, initial, keys, pads, type Band } from "./deck";
import type { Library, DailyTrial as Trial } from "./models";
import { request } from "./http";
import "./daily.css";

function wave(clip: AudioBuffer) {
  const d = clip.getChannelData(0);
  return Array.from({ length: 480 }, (_, i) => {
    const slice = d.subarray((i * d.length) / 480, ((i + 1) * d.length) / 480);
    const peak = Math.max(...slice, -Math.min(...slice)) * 27;
    return "M" + i + " " + (28 - peak) + "v" + 2 * peak;
  }).join("");
}
function Drums({ deck, pause }: { deck: Deck; pause: () => void }) {
  const [beat, run] = useState(false),
    [tempo, bpm] = useState(deck.rate),
    [swing, set] = useState(deck.swing);
  const tap = useRef(0),
    root = useRef<HTMLDivElement>(null);
  function rate(n: number) {
    deck.rate = Math.min(220, Math.max(40, n));
    bpm(deck.rate);
  }
  useEffect(() => {
    function press(e: KeyboardEvent) {
      if (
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
      if (e.key.length === 1 && i >= 0)
        root.current?.querySelectorAll("button")[i]?.click();
    }
    function reset() {
      run(false);
    }
    window.addEventListener("keydown", press);
    window.addEventListener("deckstop", reset);
    return () => {
      window.removeEventListener("keydown", press);
      window.removeEventListener("deckstop", reset);
    };
  }, []);
  return (
    <section className="drums">
      <h2>
        <Grid3X3 />
        Drum Pad <Link to="/studio">16 bước →</Link>
      </h2>
      <div ref={root} className="pads">
        {pads.map((n, i) => (
          <button
            key={n}
            onClick={(e) => {
              pause();
              deck.hit(i);
              if (!matchMedia("(prefers-reduced-motion: reduce)").matches)
                e.currentTarget.animate(
                  [{ background: "#526276" }, { background: "var(--raised)" }],
                  160,
                );
            }}
          >
            <small>{keys[i].toUpperCase()}</small>
            {n}
          </button>
        ))}
      </div>
      <div className="strip">
        <label>
          Tempo{" "}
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
            if (beat) deck.silence();
            else deck.sequence();
            run(!beat);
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
            Math.pow(11025 / 20, clamp((e.clientX - r.left) / r.width, 0, 1)),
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
        EQ Analyzer
      </h2>
      <small>
        {open
          ? "Đáp ứng EQ (dB) · phổ A (dBFS)"
          : "Phổ A · đỉnh từng dải (dBFS)"}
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
              cx={(320 * Math.log(band.hz / 20)) / Math.log(11025 / 20)}
              cy={50 - (band.db * 50) / 12}
              r="5"
              fill="var(--peach)"
            />
          </>
        )}
      </svg>
      <div className="ticks logTicks">
        20 Hz
        {[100, 500, 2000].map((hz) => (
          <span
            key={hz}
            style={{
              left: (100 * Math.log(hz / 20)) / Math.log(11025 / 20) + "%",
            }}
          >
            {hz === 2000 ? "2k" : hz}
          </span>
        ))}
        <em>11k</em>
      </div>
      <div className="strip">
        {(["hz", "db", "q"] as const).map((k, i) => (
          <label key={k}>
            {["Hz", "dB", "Q"][i]}
            <input
              disabled={!open}
              type="number"
              min={[20, -12, 0.1][i]}
              max={[11025, 12, 12][i]}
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
          <button onClick={() => play(3)}>Nghe EQ</button>
          <button onClick={() => play(0)}>Bypass</button>
          <button
            disabled={!undo.current.length}
            onClick={() => apply(undo.current.pop()!, false)}
          >
            Hoàn tác
          </button>
          <button onClick={() => apply(initial)}>Đặt lại</button>
        </div>
      ) : (
        <small>Mở chỉnh EQ sau khi trả lời</small>
      )}
    </section>
  );
}
export function Daily({ data }: { data: Library }) {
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
  const seek = useRef<HTMLInputElement>(null),
    clock = useRef<HTMLOutputElement>(null),
    line = useRef<HTMLDivElement>(null),
    [waves, show] = useState<string[]>([]);
  useEffect(() => {
    const d = new Deck();
    let alive = true;
    sessionStorage.setItem("dailyEQ", id);
    request<Trial>("daily/" + id, "POST")
      .then(async (t) => {
        if (!alive) return;
        await d.load(id);
        if (alive) {
          set(t);
          show(d.clips.slice(0, 2).map(wave));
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
    window.addEventListener("focus", sync);
    window.addEventListener("blur", stop);
    window.addEventListener("pagehide", stop);
    return () => {
      alive = false;
      window.clearTimeout(timer);
      window.removeEventListener("focus", sync);
      window.removeEventListener("pagehide", stop);
      window.removeEventListener("blur", stop);
      d.close();
    };
  }, [id]);
  function paint(t: number) {
    if (seek.current) seek.current.value = String(t);
    if (clock.current) clock.current.value = t.toFixed(2) + " / 4 s";
    if (line.current) line.current.style.left = t * 25 + "%";
  }
  useEffect(() => {
    if (!deck || playing < 0) return;
    let frame = 0;
    function tick() {
      paint(deck!.position());
      frame = requestAnimationFrame(tick);
    }
    tick();
    return () => cancelAnimationFrame(frame);
  }, [deck, playing]);
  if (!deck || !trial)
    return <p role="status">{error || "Đang chuẩn bị mẫu nghe…"}</p>;
  function pause() {
    deck!.stop();
    mark(-1);
    paint(deck!.offset);
  }
  function play(i: number) {
    window.dispatchEvent(new Event("deckstop"));
    deck!.play(i, () => {
      mark(-1);
      paint(deck!.left);
    });
    mark(i);
  }
  function move(t: number) {
    pause();
    deck!.offset = t;
    paint(t);
    if (playing >= 0) play(playing);
  }
  async function answer(guess: string) {
    if (busy) return;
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
      } else say("Chưa lưu được. Tải lại để kiểm tra lượt này.");
    } finally {
      wait(false);
    }
  }
  const done = !!trial.answer,
    study = trial.guess === "study",
    correct = trial.guess === trial.answer;
  const due = data.lessons.find((l) => l.due);
  const clap = trial.clap;
  return (
    <div className="daily">
      <section className="wave">
        <h2>
          <AudioLines />
          Nhận biết thay đổi EQ <small>Cơ bản</small>
        </h2>
        <div className="waves">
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
        <div className="ticks">
          0 s<span>1</span>
          <span>2</span>
          <span>3</span>4 s
        </div>
        <div className="strip transport">
          <button
            className="cta"
            aria-label={playing >= 0 ? "Tạm dừng" : "Phát mẫu"}
            onClick={() => (playing >= 0 ? pause() : play(deck.selected))}
          >
            {playing >= 0 ? <Pause /> : <Play />}
          </button>
          {["A", "B", "X"].map((n, i) => (
            <button
              key={n}
              aria-pressed={playing === i}
              onClick={() => play(i)}
            >
              Nghe {n}
            </button>
          ))}
          <output ref={clock}>0.00 / 4 s</output>
          <button
            aria-label="Lặp đoạn"
            aria-pressed={loop}
            onClick={() => {
              deck.loop = !loop;
              repeat(!loop);
              move(deck.position());
            }}
          >
            <Repeat2 />
          </button>
          <input
            aria-label="Âm lượng"
            type="range"
            defaultValue={64}
            onChange={(e) => (deck.out.gain.value = +e.target.value / 100)}
          />
        </div>
        <div className="strip">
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
          <small title="Hai bản có cùng mức năng lượng trung bình">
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
                {study ? "Tự học" : correct ? "Chính xác" : "Chưa đúng"} · X là{" "}
                {trial.answer}
              </b>
              <button
                className="cta"
                onClick={() => {
                  ready(undefined);
                  repeat(true);
                  range([0, 4]);
                  mark(-1);
                  next(crypto.randomUUID());
                }}
              >
                Lượt mới
              </button>
            </>
          ) : (
            <>
              <b>X giống bản nào?</b>
              {["A", "B"].map((n) => (
                <button key={n} disabled={busy} onClick={() => answer(n)}>
                  X giống {n}
                </button>
              ))}
              <button disabled={busy} onClick={() => answer("study")}>
                Xem lời giải
              </button>
            </>
          )}
        </div>
        {error && <p role="alert">{error}</p>}
      </section>
      <section className="coach">
        <h2>
          <Headphones />
          AI Coach
        </h2>
        <small>Gợi ý theo bài</small>
        <p>
          {done
            ? "B giảm 6 dB tại 2,5 kHz (Q 1) trước cân mức. Hãy so độ sáng của tiếng vỗ tay với A."
            : "EQ thay đổi độ sáng của âm. Nghe tiếng vỗ tay ở giây 0,5 rồi so A và B với X."}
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
      <Drums deck={deck} pause={pause} />
      <section className="master">
        <h2>
          <Medal />
          Skill Mastery
        </h2>
        <b>Phân biệt EQ</b>
        <p>
          {trial.total
            ? trial.correct + "/" + trial.total + " lượt đúng"
            : "Chưa có lượt chấm"}
        </p>
        <small>
          {trial.total < 3
            ? "Cần thêm lượt luyện · So tiếng vỗ tay trong cả ba nguồn."
            : "Kết quả chỉ áp dụng cho mẫu này. Thử lại với tệp khác để kiểm tra."}
        </small>
        <Link to="/progress">
          {data.rewards.achievements.length || "Xem"} huy hiệu →
        </Link>
      </section>
      <section className="quests">
        <h2>
          <ListChecks />
          Daily Quests
        </h2>
        <a href="#daily">
          {trial.today >= 3 ? "✓ " : ""}Luyện ABX{" "}
          <b>{Math.min(3, trial.today)}/3</b>
        </a>
        <Link to="/practice/clap">
          {clap ? "✓ " : ""}Sửa đúng clap <b>{+clap}/1</b>
        </Link>
        {due && (
          <Link to={"/learn/" + due.id}>
            Ôn · {due.title} <b>0/1</b>
          </Link>
        )}
      </section>
    </div>
  );
}
