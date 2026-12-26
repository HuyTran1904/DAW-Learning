import { useEffect, useMemo, useRef, useState } from "react";
import { matchGain, monoClip, type Clip } from "./comparison10";
import { claimPlayback, observePlayback } from "./playbackFocus";

type Channel = "A" | "B" | "X";
const random = (): Channel =>
  crypto.getRandomValues(new Uint8Array(1))[0] % 2 ? "A" : "B";
function plot(clip: Clip, seconds: number) {
  const samples = clip.channels[0];
  return Array.from({ length: 320 }, (_, i) => {
    let peak = 0;
    const end = Math.min(
      samples.length,
      Math.floor(((i + 1) * seconds * clip.rate) / 320),
    );
    for (let k = Math.floor((i * seconds * clip.rate) / 320); k < end; k++)
      for (const channel of clip.channels)
        peak = Math.min(1, Math.max(peak, Math.abs(channel[k])));
    return "M" + i + " " + (36 - peak * 38) + "v" + 2 * peak * 38;
  }).join("");
}

type Playing = {
  nodes: AudioBufferSourceNode[];
  volume: GainNode[];
  start: number;
  offset: number;
  speed: number;
  left: number;
  right: number;
  loop: boolean;
};
export function SyncedPlayer({
  pair,
  explain,
  preserve = false,
  seconds = 2,
  ceiling = 1,
}: {
  pair: [Clip, Clip];
  explain: string;
  preserve?: boolean;
  seconds?: number;
  ceiling?: number;
}) {
  const ctx = useRef<AudioContext | null>(null);
  const live = useRef<Playing | null>(null);
  const position = useRef(0);
  const [time, paint] = useState(0),
    [source, pick] = useState<Channel>("A");
  const [running, run] = useState(false),
    [error, fail] = useState("");
  const [gain, volume] = useState(0.52),
    [mute, muteTo] = useState(false);
  const [speed, rate] = useState(1),
    [loop, repeat] = useState(true),
    [mono, fold] = useState(false);
  const [left, from] = useState(0),
    [right, to] = useState(seconds);
  const [match, level] = useState(!preserve);
  const [loading, wait] = useState(false);
  const [secret, choose] = useState(random),
    [guess, answer] = useState("");
  const [totals, tally] = useState({ right: 0, wrong: 0, unsure: 0 });
  const [heard, remember] = useState<Channel[]>([]);
  const listening = useMemo(
    () =>
      mono ? ([monoClip(pair[0]), monoClip(pair[1])] as [Clip, Clip]) : pair,
    [mono, pair],
  );
  const trims = useMemo(
    () => (match ? matchGain(...listening) : [1, 1]),
    [match, listening],
  );
  const waves = useMemo(
    () => pair.map((c) => plot(c, seconds)),
    [pair, seconds],
  );
  const canCompare = useMemo(() => {
    const [a, b] = listening;
    if (a.rate !== b.rate)
      return listening.some((c) =>
        c.channels.some((x) =>
          x
            .subarray(Math.round(left * c.rate), Math.round(right * c.rate))
            .some((s) => Math.abs(s) > 1e-6),
        ),
      );
    for (let c = 0; c < Math.max(a.channels.length, b.channels.length); c++) {
      const x = a.channels[c] ?? a.channels[0],
        y = b.channels[c] ?? b.channels[0];
      for (
        let i = Math.round(left * a.rate);
        i < Math.round(right * a.rate);
        i++
      ) {
        if (Math.abs((x[i] ?? 0) * trims[0] - (y[i] ?? 0) * trims[1]) > 1e-6)
          return true;
      }
    }
    return false;
  }, [listening, trims, left, right]);
  const index = (s: Channel) => ((s === "X" ? secret : s) === "A" ? 0 : 1);
  const target = (s: Channel, i: number) =>
    !mute && i === index(s) ? gain * trims[i] * ceiling : 0;
  function at() {
    const p = live.current;
    if (!p || !ctx.current) return position.current;
    const t =
      p.offset + Math.max(0, ctx.current.currentTime - p.start) * p.speed;
    return p.loop
      ? p.left + ((t - p.left) % (p.right - p.left))
      : Math.min(p.right, t);
  }
  function seek(t: number) {
    position.current = t;
    paint(t);
  }
  function pause() {
    const p = live.current;
    if (!p) return;
    wait(false);
    seek(at());
    live.current = null;
    run(false);
    if (ctx.current?.state === "closed") return;
    const now = ctx.current!.currentTime;
    p.nodes.forEach((node, i) => {
      const channel = p.volume[i];
      channel.gain.cancelAndHoldAtTime(now);
      channel.gain.linearRampToValueAtTime(0, now + 0.005);
      node.onended = () => {
        node.disconnect();
        channel.disconnect();
      };
      node.stop(now + 0.006);
    });
  }
  useEffect(() => {
    const release = observePlayback(ctx, pause);
    window.addEventListener("blur", pause);
    return () => {
      release();
      window.removeEventListener("blur", pause);
      pause();
      void ctx.current?.close();
      ctx.current = null;
    };
  }, []);
  useEffect(() => {
    if (!running) return;
    const timer = window.setInterval(() => paint(at()), 40);
    return () => window.clearInterval(timer);
  }, [running]);
  function switchTo(next: Channel) {
    pick(next);
    const p = live.current;
    if (!p) return;
    const now = ctx.current!.currentTime;
    p.volume.forEach((g, i) => {
      g.gain.cancelAndHoldAtTime(now);
      g.gain.linearRampToValueAtTime(target(next, i), now + 0.009);
    });
  }
  useEffect(() => {
    if (live.current) switchTo(source);
  }, [gain, mute, trims]);
  useEffect(() => {
    if (!running || mute || !gain || heard.includes(source)) return;
    const since = ctx.current?.currentTime ?? 0;
    const timer = window.setInterval(() => {
      const audio = ctx.current,
        p = live.current;
      if (
        audio?.state === "running" &&
        p &&
        audio.currentTime - Math.max(since, p.start) >= 0.1
      ) {
        window.clearInterval(timer);
        remember((prev) => [...prev, source]);
      }
    }, 35);
    return () => window.clearInterval(timer);
  }, [source, running, gain, mute, heard]);
  function play(next: Channel = source, offset = position.current) {
    if (live.current) {
      switchTo(next);
      return;
    }
    fail("");
    pick(next);
    try {
      claimPlayback(ctx);
      if (ctx.current?.state === "closed") ctx.current = null;
      const audio = (ctx.current ??= new AudioContext());
      const ready = audio.resume();
      const start = audio.currentTime + 0.018;
      if (offset < left || offset >= right) offset = left;
      const nodes: AudioBufferSourceNode[] = [],
        volume: GainNode[] = [];
      const p = { nodes, volume, start, offset, speed, left, right, loop };
      live.current = p;
      const blocked = () => {
        if (live.current !== p) return;
        pause();
        void audio.close().catch(() => {});
        ctx.current = null;
        fail("Không mở được đầu ra. Kiểm tra thiết bị rồi bấm phát lại.");
      };
      wait(true);
      const timer = window.setTimeout(blocked, 3500);
      void ready
        .then(() => {
          if (live.current === p) wait(false);
        }, blocked)
        .finally(() => clearTimeout(timer));
      listening.forEach((clip, i) => {
        const b = audio.createBuffer(
          clip.channels.length,
          Math.round(clip.rate * seconds),
          clip.rate,
        );
        clip.channels.forEach((x, k) => b.getChannelData(k).set(x));
        const node = audio.createBufferSource(),
          g = audio.createGain();
        node.buffer = b;
        node.loop = loop;
        node.loopStart = left;
        node.loopEnd = right;
        node.playbackRate.value = speed;
        g.gain.value = target(next, i);
        node.connect(g).connect(audio.destination);
        node.onended = () => {
          node.disconnect();
          g.disconnect();
          if (live.current === p) {
            live.current = null;
            run(false);
            seek(right);
          }
        };
        if (loop) node.start(start, offset);
        else node.start(start, offset, right - offset);
        nodes.push(node);
        volume.push(g);
      });
      run(true);
    } catch {
      pause();
      fail("Chưa phát được. Kiểm tra thiết bị và thử lại.");
    }
  }
  function move(value: number) {
    const was = !!live.current;
    pause();
    seek(value);
    if (was && value < right) play(source, value);
  }
  function submitTrial(choice: string) {
    if (guess || !canCompare || new Set(heard).size < 3) return;
    answer(choice);
    const key =
      choice === "?" ? "unsure" : choice === secret ? "right" : "wrong";
    tally((t) => ({ ...t, [key]: t[key] + 1 }));
  }
  function resetTrial(keepTotals = false) {
    if (!keepTotals) tally({ right: 0, wrong: 0, unsure: 0 });
    pause();
    seek(left);
    remember([]);
    answer("");
    choose(random());
  }
  function reset() {
    tally({ right: 0, wrong: 0, unsure: 0 });
    pause();
    seek(0);
    pick("A");
    volume(0.52);
    muteTo(false);
    rate(1);
    repeat(true);
    fold(false);
    from(0);
    to(seconds);
    level(!preserve);
    choose(random());
    answer("");
    remember([]);
    fail("");
  }
  return (
    <section
      className="player10"
      tabIndex={0}
      aria-label="Máy nghe đồng bộ"
      onKeyDown={(e) => {
        if (e.target !== e.currentTarget) return;
        if (e.code === "Space") {
          e.preventDefault();
          if (running) pause();
          else play();
        }
        if (e.code === "Escape") {
          pause();
          seek(left);
        }
        if (["a", "b", "x"].includes(e.key.toLowerCase()))
          play(e.key.toUpperCase() as Channel);
      }}
    >
      <div className="signal10">
        <strong>Nghe đối chiếu</strong>
        <output>
          {time.toFixed(2).replace(".", ",")} /{" "}
          {seconds.toFixed(2).replace(".", ",")} s
        </output>
      </div>
      <svg
        viewBox="0 0 320 144"
        preserveAspectRatio="none"
        aria-label="Dạng sóng A và B, không hiển thị X"
        role="img"
      >
        {waves.map((d, i) => (
          <g key={i} transform={`translate(0 ${72 * i})`}>
            <path d={d} stroke={i ? "#ba9aec" : "#73d2e5"} strokeWidth=".78" />
            <text x="4" y="13" fill="white" fontSize="10">
              {i ? "B" : "A"}
            </text>
          </g>
        ))}
        <rect
          x={(left * 320) / seconds}
          y="0"
          width={((right - left) * 320) / seconds}
          height="144"
          fill="#99c9ff0d"
          stroke="#a2caf34d"
        />
        <path
          d={`M${(time * 320) / seconds} 0v144`}
          stroke="#ffd4a6"
          strokeWidth="1.2"
        />
      </svg>
      <input
        type="range"
        aria-label="Vị trí phát"
        value={time}
        step=".005"
        min={left}
        max={right}
        onChange={(e) => move(+e.target.value)}
      />
      <div className="transport10">
        {(["A", "B", "X"] as const).map((s) => (
          <button
            key={s}
            onClick={() => play(s)}
            aria-pressed={running && source === s}
          >
            Nghe {s}
          </button>
        ))}
        <button onClick={() => (running ? pause() : play())}>
          {running ? "Tạm dừng" : "Phát"}
        </button>
        <button
          onClick={() => {
            pause();
            seek(left);
          }}
        >
          Dừng
        </button>
        <button
          onClick={() => {
            pause();
            play(source, left);
          }}
        >
          Từ đầu
        </button>
      </div>
      <div className="transport10">
        <label>
          <input
            type="checkbox"
            disabled={preserve}
            checked={match}
            onChange={(e) => {
              resetTrial();
              level(e.target.checked);
            }}
          />{" "}
          Cân RMS
        </label>
        <label>
          <input
            type="checkbox"
            checked={mono}
            onChange={(e) => {
              resetTrial();
              fold(e.target.checked);
            }}
          />{" "}
          Mono
        </label>
        <label>
          <input
            type="checkbox"
            checked={loop}
            onChange={(e) => {
              pause();
              repeat(e.target.checked);
            }}
          />{" "}
          Lặp
        </label>
        <button aria-pressed={mute} onClick={() => muteTo(!mute)}>
          {mute ? "Bật tiếng" : "Tắt tiếng"}
        </button>
        <input
          type="range"
          min={0}
          max={1}
          step=".01"
          aria-label="Âm lượng"
          value={gain}
          onChange={(e) => volume(+e.target.value)}
        />
      </div>
      <details>
        <summary>Đặt mốc, tốc độ và phím tắt</summary>
        <div className="transport10">
          <button
            disabled={time > right - 0.05}
            onClick={() => {
              resetTrial();
              from(time);
              seek(time);
            }}
          >
            Đầu {left.toFixed(2)} s
          </button>
          <button
            disabled={time < left + 0.05}
            onClick={() => {
              resetTrial();
              to(time);
              seek(left);
            }}
          >
            Cuối {right.toFixed(2)} s
          </button>
          <label>
            Tốc độ · đổi cả cao độ{" "}
            <select
              value={speed}
              onChange={(e) => {
                resetTrial();
                rate(+e.target.value);
              }}
            >
              {[0.5, 0.75, 1, 1.25].map((n) => (
                <option key={n} value={n}>
                  {n}×
                </option>
              ))}
            </select>
          </label>
          <button onClick={reset}>Đặt lại</button>
        </div>
        <p>
          Đưa tiêu điểm tới máy nghe. Phím cách phát hoặc tạm dừng, A/B/X chuyển
          bản, Esc dừng. Đặt mốc trên thanh tua rồi bấm Đầu hoặc Cuối. Chọn nơi
          tín hiệu nhỏ để giảm tiếng tách khi lặp.
        </p>
      </details>
      {loading && <p role="status">Đang mở thiết bị…</p>}
      {error && <p role="alert">{error}</p>}
      <p>
        {canCompare
          ? "X trùng với bản nào? Nghe cả ba trước khi chọn."
          : "Không phát hiện chênh lệch mẫu trên 0,000001 ở vùng nghe này. Đổi mốc hoặc thiết lập để thử X."}
      </p>
      <div className="transport10">
        {["A", "B", "?"].map((s) => (
          <button
            key={s}
            disabled={!canCompare || !!guess || new Set(heard).size < 3}
            onClick={() => submitTrial(s)}
          >
            {s === "?" ? "Chưa chắc" : "X giống " + s}
          </button>
        ))}
        {guess && <button onClick={() => resetTrial(true)}>Lượt khác</button>}
      </div>
      {totals.right + totals.wrong + totals.unsure > 0 && (
        <p className="rounds10">
          Trong phiên · {totals.right} đúng · {totals.wrong} sai ·{" "}
          {totals.unsure} chưa chắc. Đổi mốc, tốc độ, mono hoặc cân mức sẽ đếm
          lại. Không ghi điểm vào sổ.
        </p>
      )}
      {guess && (
        <p role="status">
          {guess === secret ? "Đúng ở lượt này." : "X là bản " + secret + "."}{" "}
          {explain}
        </p>
      )}
    </section>
  );
}
