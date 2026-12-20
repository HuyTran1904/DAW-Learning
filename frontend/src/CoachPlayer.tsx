import { useEffect, useMemo, useRef, useState } from "react";
import type { CoachClip } from "./models";

// Coach previews are little-endian WAVE_FORMAT_IEEE_FLOAT. Read real peaks,
// including both channels so an inverted stereo pair never looks silent.
function analyze(clip: CoachClip) {
  const raw = Uint8Array.from(atob(clip.wav), (c) => c.charCodeAt(0));
  const view = new DataView(raw.buffer);
  const peaks = new Float32Array(360);
  let energy = 0,
    count = 0;
  for (let p = 12; p + 8 <= raw.length;) {
    const size = view.getUint32(p + 4, true);
    if (p + 8 + size > raw.length) break;
    if (view.getUint32(p) === 0x64617461) {
      for (let j = 0; j + 4 <= size; j += 4) {
        const sample = view.getFloat32(p + 8 + j, true);
        const i = Math.floor((j * peaks.length) / size);
        peaks[i] = Math.max(peaks[i], Math.abs(sample));
        energy += sample * sample;
        count++;
      }
      break;
    }
    p += 8 + size + (size % 2);
  }
  return {
    rms: count ? Math.sqrt(energy / count) : 0,
    shape: Array.from(peaks, (x, i) =>
      x ? "M" + i + " " + (30 - 29 * x) + "v" + 58 * x : "",
    ).join(" "),
  };
}

export function CoachPlayer({
  clips,
  range,
  stop,
  say,
}: {
  clips: CoachClip[];
  range: number[];
  stop?: () => void;
  say: (s: string) => void;
}) {
  const data = useMemo(() => clips.map(analyze), [clips]);
  const [index, select] = useState(0);
  const [speed, changeSpeed] = useState(1);
  const [loop, repeat] = useState(false);
  const [match, level] = useState(false);
  const [position, seek] = useState(0);
  const player = useRef<HTMLAudioElement | null>(null);
  const length = range[1] - range[0];
  const target = Math.min(...data.filter((x) => x.rms > 0).map((x) => x.rms));
  const gain = (i: number) =>
    match && data[i].rms > 0 ? target / data[i].rms : 1;
  useEffect(() => {
    function halt() {
      const audio = player.current;
      player.current = null;
      if (audio) {
        audio.pause();
        audio.removeAttribute("src");
        audio.load();
      }
    }
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") {
        halt();
        say("Đã dừng");
      }
    }
    window.addEventListener("stopcoach", halt);
    window.addEventListener("keydown", escape);
    return () => {
      window.removeEventListener("stopcoach", halt);
      window.removeEventListener("keydown", escape);
      halt();
    };
  }, [say]);
  function listen(i: number) {
    const previous = player.current;
    const cursor = previous?.ended ? 0 : (previous?.currentTime ?? position);
    window.dispatchEvent(new Event("stopcoach"));
    stop?.();
    const audio = new Audio("data:audio/wav;base64," + clips[i].wav);
    player.current = audio;
    audio.loop = loop;
    audio.playbackRate = speed;
    audio.volume = gain(i);
    audio.currentTime = cursor >= length ? 0 : cursor;
    select(i);
    audio.ontimeupdate = () => {
      if (player.current === audio) seek(Math.min(length, audio.currentTime));
    };
    audio.onended = () => {
      if (player.current === audio) {
        seek(0);
        say("Đã nghe hết mốc");
      }
    };
    void audio
      .play()
      .then(() => {
        if (player.current === audio) say("Đang nghe " + clips[i].name);
      })
      .catch(() => {
        if (player.current === audio) say("Không phát được. Hãy thử lại.");
      });
  }
  return (
    <div className="coachPlayer">
      <div className="tools">
        {clips.map((clip, i) => (
          <button
            key={clip.name}
            aria-pressed={index === i}
            onClick={() => listen(i)}
          >
            {clip.name}
          </button>
        ))}
        <button
          onClick={() => {
            window.dispatchEvent(new Event("stopcoach"));
            seek(0);
            say("Đã dừng");
          }}
        >
          Dừng nghe
        </button>
      </div>
      <svg
        viewBox="0 0 360 60"
        preserveAspectRatio="none"
        role="img"
        aria-label={"Dạng sóng " + clips[index].name}
      >
        <path d="M0 30H360" stroke="#728599" strokeWidth=".35" />
        <path d={data[index].shape} stroke="currentColor" strokeWidth=".78" />
        <path
          d={"M" + (position / length) * 360 + " 0v60"}
          stroke="#ffd699"
          strokeWidth="1.4"
        />
      </svg>
      <input
        aria-label="Vị trí trong đoạn nghe"
        type="range"
        min={0}
        max={length}
        step={0.001}
        value={position}
        onChange={(e) => {
          const x = Number(e.target.value);
          seek(x);
          if (player.current) player.current.currentTime = x;
        }}
      />
      <div className="tools">
        <small>{(range[0] + position).toFixed(3)} s</small>
        <label>
          Tốc độ nghe{" "}
          <select
            value={speed}
            onChange={(e) => {
              const value = Number(e.target.value);
              changeSpeed(value);
              if (player.current) player.current.playbackRate = value;
            }}
          >
            {[0.5, 0.75, 1, 1.25].map((n) => (
              <option key={n} value={n}>
                {n}×
              </option>
            ))}
          </select>
        </label>
        <label>
          <input
            type="checkbox"
            checked={loop}
            onChange={(e) => {
              repeat(e.target.checked);
              if (player.current) player.current.loop = e.target.checked;
            }}
          />
          Lặp đoạn
        </label>
        <label>
          <input
            type="checkbox"
            checked={match}
            onChange={(e) => {
              level(e.target.checked);
              if (player.current)
                player.current.volume =
                  e.target.checked && data[index].rms
                    ? target / data[index].rms
                    : 1;
            }}
          />
          Cân RMS khi nghe
        </label>
        <span>
          {data[index].rms
            ? "Hệ số nghe × " + gain(index).toFixed(3)
            : "Im lặng · không bù mức"}
        </span>
      </div>
    </div>
  );
}
