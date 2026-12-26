import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  arrange,
  arrangements,
  midi10,
  sections,
  tracks,
  type Track,
} from "./arrange10";
import { wave24 } from "./pcm10";
import { claimPlayback, observePlayback } from "./playbackFocus";
import { saveBlob } from "./song";
import "./arrange10.css";
const rate = 48000;
type Channel = { mute: boolean; solo: boolean; level: number };
type Prepared = { items: [Track, Float32Array][]; ms: number };
type NodePair = { node: AudioBufferSourceNode; gain: GainNode; name: Track };
const initial = () =>
  tracks.map(() => ({ mute: false, solo: false, level: 1 }));
function gainFor(row: Channel, mix: Channel[]) {
  return row.mute || (!row.solo && mix.some((m) => m.solo)) ? 0 : row.level;
}
export default function Arranger() {
  const [style, set] = useState("V-Pop"),
    [bars, length] = useState(8),
    [revision, retry] = useState(0);
  return (
    <div className="arrange10">
      <Link to="/studio">← Studio</Link>
      <h1>Phối theo từng bè</h1>
      <div className="tools">
        <label>
          Phong cách gợi ý
          <select value={style} onChange={(e) => set(e.target.value)}>
            {Object.keys(arrangements).map((n) => (
              <option key={n}>{n}</option>
            ))}
          </select>
        </label>
        <label>
          Độ dài
          <select value={bars} onChange={(e) => length(+e.target.value)}>
            {[1, 4, 8, 16, 24].map((n) => (
              <option value={n} key={n}>
                {n} ô {n === 24 ? "· cả bài ngắn" : ""}
              </option>
            ))}
          </select>
        </label>
      </div>
      <Mixer
        key={[style, bars, revision].join("-")}
        style={style}
        bars={bars}
        retry={() => retry(revision + 1)}
      />
    </div>
  );
}
function Mixer({
  style,
  bars,
  retry,
}: {
  style: string;
  bars: number;
  retry: () => void;
}) {
  const plan = useMemo(() => arrange(style, bars), [style, bars]);
  const { score, symbols } = plan;
  const [mix, change] = useState(initial);
  const [original, compare] = useState(false);
  const [error, warn] = useState("");
  const [data, load] = useState<Prepared>();
  const audio = useRef<AudioContext | null>(null),
    active = useRef<NodePair[]>([]);
  const [playing, run] = useState(false),
    [position, paint] = useState(0);
  const offset = useRef(0),
    start = useRef(0);
  const duration = (score.beats * 60) / score.bpm;
  const liveMix = original ? initial() : mix;
  const amount = (name: Track) =>
    gainFor(liveMix[tracks.indexOf(name)], liveMix);
  function stop() {
    const ctx = audio.current;
    const nodes = active.current;
    active.current = [];
    if (ctx && nodes.length) {
      const now = ctx.currentTime;
      offset.current = Math.max(0, now - start.current) % duration;
      for (const { node, gain } of nodes) {
        gain.gain.cancelAndHoldAtTime(now);
        gain.gain.linearRampToValueAtTime(0, now + 0.006);
        node.onended = () => {
          node.disconnect();
          gain.disconnect();
        };
        node.stop(now + 0.008);
      }
    }
    run(false);
  }
  useEffect(() => {
    const worker = new Worker(new URL("./partsWorker.ts", import.meta.url), {
      type: "module",
    });
    worker.onmessage = ({ data }) => {
      load(data);
      worker.terminate();
    };
    worker.onerror = () => warn("Không dựng được bè. Thử đoạn ngắn hơn.");
    worker.postMessage({ style, bars });
    const off = observePlayback(audio, stop);
    window.addEventListener("blur", stop);
    return () => {
      worker.terminate();
      off();
      window.removeEventListener("blur", stop);
      stop();
      void audio.current?.close();
      audio.current = null;
    };
  }, [style, bars]);
  useEffect(() => {
    if (!playing) return;
    const timer = window.setInterval(() => {
      if (audio.current)
        paint(
          Math.max(0, audio.current.currentTime - start.current) % duration,
        );
    }, 50);
    return () => clearInterval(timer);
  }, [playing, duration]);
  useEffect(() => {
    if (!audio.current) return;
    const now = audio.current.currentTime;
    for (const { gain, name } of active.current) {
      gain.gain.cancelAndHoldAtTime(now);
      gain.gain.linearRampToValueAtTime(amount(name), now + 0.012);
    }
  }, [mix, original]);
  function play(at = offset.current) {
    if (!data) return;
    stop();
    warn("");
    try {
      claimPlayback(audio);
      const ctx = (audio.current ??= new AudioContext());
      const nodes = active.current;
      const ready = ctx.resume();
      void ready.catch(() => {
        if (active.current === nodes) {
          stop();
          warn("Kiểm tra đầu ra rồi thử lại.");
        }
      });
      for (const [name, signal] of data.items) {
        const buffer = ctx.createBuffer(1, signal.length, rate);
        buffer.getChannelData(0).set(signal);
        const node = ctx.createBufferSource();
        node.buffer = buffer;
        node.loop = true;
        const gain = ctx.createGain();
        gain.gain.value = amount(name);
        node.connect(gain).connect(ctx.destination);
        nodes.push({ node, gain, name });
      }
      const when = ctx.currentTime + 0.025;
      start.current = when - at;
      nodes.forEach(({ node }) => node.start(when, at));
      run(true);
    } catch {
      stop();
      warn("Không mở được đầu ra. Kiểm tra thiết bị rồi thử lại.");
    }
  }
  function jump(bar: number) {
    const time = (duration * bar) / bars;
    if (playing) play(time);
    else {
      offset.current = time;
      paint(time);
    }
  }
  function patch(i: number, delta: Partial<Channel>) {
    compare(false);
    change(mix.map((r, j) => (i === j ? { ...r, ...delta } : r)));
  }
  function download(name?: Track) {
    if (!data) return;
    const pcm = new Float32Array(data.items[0][1].length);
    for (const [lane, x] of data.items) {
      if (name && lane !== name) continue;
      const scale = name ? 1 : amount(lane);
      for (let i = 0; i < x.length; i++) pcm[i] += scale * x[i];
    }
    saveBlob(
      new Blob([wave24([pcm], rate)], { type: "audio/wav" }),
      style + "-" + bars + "-" + (name ?? "mix") + ".wav",
    );
  }
  const silent = !tracks.some(amount);
  const bar = Math.floor((position * bars) / duration);
  return (
    <>
      <p>
        {score.bpm} BPM · 4/4 · Đô trưởng / La thứ tự nhiên · {plan.kit} ·{" "}
        {plan.bass} · {plan.keys}
      </p>
      <p>
        {arrangements[style][9]} Đây là bài tập tiết tấu và hòa âm mô phỏng. Tên
        phong cách gợi ý hướng thử.
      </p>
      <div className="tools">
        <button
          className="action10"
          disabled={!data || (!playing && silent)}
          onClick={() => (playing ? stop() : play())}
        >
          {playing ? "Tạm dừng" : "Phát bản phối"}
        </button>
        <button
          onClick={() => {
            stop();
            offset.current = 0;
            paint(0);
          }}
        >
          Dừng
        </button>
        <button aria-pressed={original} onClick={() => compare(!original)}>
          {original ? "A · Gốc" : "B · Bàn trộn"} · chuyển A/B
        </button>
        <button
          onClick={() => {
            change(initial());
            compare(false);
          }}
        >
          Đặt lại mức
        </button>
        <output>
          {data
            ? "Ô " +
              (bar + 1) +
              " · " +
              symbols[bar] +
              " · " +
              position.toFixed(1) +
              " s"
            : "Đang dựng bè trên máy…"}
        </output>
      </div>
      {error && (
        <p role="alert">
          {error}
          <button onClick={retry}>Thử lại</button>
        </p>
      )}
      {silent && <p>Tất cả bè đều đang tắt. Mở một bè hoặc chuyển về A.</p>}
      <div className="parts10">
        {symbols.map((chord, i) => (
          <button
            aria-current={i === bar ? "step" : undefined}
            onClick={() => jump(i)}
            key={i}
            title={"Ô " + (i + 1)}
          >
            {i + 1} · {chord}
          </button>
        ))}
      </div>
      <div className="tools">
        {bars >= 8 &&
          sections.slice(0, bars / 4).map((s, i) => (
            <button key={s} onClick={() => jump(i * 4)}>
              {s} · ô {4 * i + 1}
            </button>
          ))}
      </div>
      {tracks.map((name, i) => (
        <div key={name} role="group" aria-label={name} className="part10">
          <b>{name}</b>
          <button
            aria-pressed={liveMix[i].solo}
            onClick={() => patch(i, { solo: !mix[i].solo })}
          >
            Solo
          </button>
          <button
            aria-pressed={liveMix[i].mute}
            onClick={() => patch(i, { mute: !mix[i].mute })}
          >
            Tắt
          </button>
          <label>
            <input
              aria-label={"Mức " + name}
              type="range"
              min={0}
              max={100}
              value={Math.round(liveMix[i].level * 100)}
              onChange={(e) => patch(i, { level: +e.target.value / 100 })}
            />
            {Math.round(amount(name) * 100)}%
          </label>
          <svg
            role="img"
            aria-label={"Vị trí nốt " + name}
            viewBox={"0 0 " + bars * 160 + " 48"}
            preserveAspectRatio="none"
          >
            {score.notes
              .filter((n) => n.track === name)
              .map((n) => (
                <rect
                  key={n.tick + "-" + n.pitch}
                  x={n.tick / 12}
                  y={
                    name === "Piano"
                      ? 85 - n.pitch
                      : name === "Bass"
                        ? 60 - n.pitch
                        : 18
                  }
                  height={name === "Piano" ? 2 : 7}
                  width={n.length / 12}
                  fill={amount(name) ? "#91e7e4" : "#626f84"}
                />
              ))}
            <rect
              x={(position / duration) * bars * 160}
              y="0"
              width={bars * 1.2}
              height="48"
              fill="#ffbc89"
            />
          </svg>
          <button disabled={!data} onClick={() => download(name)}>
            WAV {name}
          </button>
        </div>
      ))}
      <div className="tools">
        <button disabled={!data || silent} onClick={() => download()}>
          WAV bản đang nghe
        </button>
        <button
          onClick={() =>
            saveBlob(
              new Blob([midi10(score)], { type: "audio/midi" }),
              style + ".mid",
            )
          }
        >
          MIDI gốc
        </button>
      </div>
      <small>
        {data && "Dựng " + Math.round(data.ms) + " ms · "}WAV mono 48 kHz / 24
        bit. Bè riêng và MIDI giữ bản A. Các nút và thanh trượt chỉnh B. Lần đầu
        A và B giống nhau. Bấm Solo hoặc hạ mức một bè rồi đổi A/B. Đặt mọi WAV
        vào cùng ô đầu Playlist trong FL Studio, giữ khoảng im mở đầu. Đổi kiểu
        hay số ô sẽ đặt lại mức.
      </small>
    </>
  );
}
