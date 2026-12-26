import { useEffect, useRef, useState } from "react";
import { StemActivity } from "./StemActivity";
import type { SectionLevel } from "./models";

const names: SectionLevel["name"][] = [
  "Intro",
  "Verse",
  "Pre-Chorus",
  "Chorus",
  "Hook",
  "Bridge",
  "Outro",
  "Interlude",
  "Drop",
  "Break",
  "Khác",
];

export function SectionEditor({ reset }: { reset: () => void }) {
  const [rows, update] = useState([0, 1]);
  const id = useRef(2);
  return (
    <fieldset className="markerEditor">
      <legend>Mốc bắt đầu mỗi phần</legend>
      <small>
        Theo thứ tự từ 0 giây đến hết WAV, mỗi phần ít nhất 0,5 giây. Có thể lặp
        lại tên.
      </small>
      <div className="markerList">
        {rows.map((key, i) => (
          <div key={key} className="tools">
            <label>
              Phần {i + 1}{" "}
              <select name="marker" defaultValue="" required>
                <option value="" disabled>
                  Chọn phần
                </option>
                {names.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
            <label>
              Giây {i + 1}{" "}
              <input
                type="number"
                name="second"
                step=".001"
                min={0}
                max={300}
                required
                readOnly={!i}
                defaultValue={!i ? 0 : ""}
              />
            </label>
            {!!i && rows.length > 2 && (
              <button
                type="button"
                aria-label={"Bỏ mốc " + (i + 1)}
                onClick={() => {
                  reset();
                  update(rows.filter((r) => r !== key));
                }}
              >
                Bỏ
              </button>
            )}
          </div>
        ))}
      </div>
      <button
        type="button"
        disabled={rows.length >= 32}
        onClick={() => {
          reset();
          update([...rows, id.current++]);
        }}
      >
        Thêm mốc
      </button>
    </fieldset>
  );
}

const dbText = (v: number | null) =>
  v === null ? "Im lặng" : v.toFixed(2) + " dBFS";

export function SectionMap({
  file,
  sections,
  curve,
  rate,
  stop,
}: {
  file: File;
  sections: SectionLevel[];
  curve: (number | null)[];
  rate: number;
  stop?: () => void;
}) {
  const duration = sections[sections.length - 1].end;
  const [at, move] = useState(0);
  const [status, say] = useState("");
  const audio = useRef<HTMLAudioElement | null>(null);
  const [playing, play] = useState<File | null>(null);
  const active = sections.filter((s) => s.start <= at).at(-1) ?? sections[0];
  const release = useRef<(() => void) | null>(null);
  useEffect(() => {
    const halt = () => {
      release.current?.();
      play(null);
      say("");
    };
    const escape = (e: KeyboardEvent) => {
      if (e.key === "Escape") halt();
    };
    window.addEventListener("stopcoach", halt);
    window.addEventListener("keydown", escape);
    return () => {
      window.removeEventListener("stopcoach", halt);
      window.removeEventListener("keydown", escape);
      release.current?.();
    };
  }, []);
  function hear(t: number, source = file) {
    stop?.();
    window.dispatchEvent(new Event("stopcoach"));
    move(t);
    const url = URL.createObjectURL(source);
    const player = new Audio(url);
    player.volume = 0.45;
    audio.current = player;
    play(source);
    release.current = () => {
      release.current = null;
      audio.current = null;
      player.onended = null;
      player.ontimeupdate = null;
      player.pause();
      player.removeAttribute("src");
      player.load();
      URL.revokeObjectURL(url);
    };
    const end = () => {
      if (audio.current !== player) return;
      release.current?.();
      play(null);
      say("");
    };
    player.onended = end;
    player.ontimeupdate = () => {
      if (player.currentTime >= Math.min(duration, t + 2.5)) end();
    };
    const start = Math.max(0, t - 1.5);
    player.currentTime = start;
    say(
      "Đang nghe từ " +
        start.toFixed(3) +
        " s" +
        (source === file ? "" : " · " + source.name),
    );
    void player.play().catch(() => {
      if (audio.current === player) {
        end();
        say("Trình duyệt chưa đọc được WAV. Thử xuất PCM 16 bit.");
      }
    });
  }
  return (
    <section className="reviewPath energyMap">
      <strong>Năng lượng theo thời gian</strong>
      <small>
        RMS so với toàn thang số · từ −60 đến 0 dBFS. Chọn mốc để nghe từ 1,5
        giây trước đến 2,5 giây sau.
      </small>
      <svg
        viewBox="0 0 800 104"
        preserveAspectRatio="none"
        role="img"
        aria-label="Biểu đồ RMS mỗi nửa giây"
        onClick={(e) => {
          const box = e.currentTarget.getBoundingClientRect();
          hear(
            Math.min(
              duration - 0.001,
              Math.max(0, ((e.clientX - box.left) * duration) / box.width),
            ),
          );
        }}
      >
        {[0, 30, 60].map((v) => (
          <line
            key={v}
            x1={0}
            y1={v * 1.6 + 4}
            x2={800}
            y2={v * 1.6 + 4}
            stroke="#3d5574"
          />
        ))}
        {curve.map((value, i) => {
          const h = Math.min(96, Math.max(0, ((value ?? -60) + 60) * 1.6));
          return (
            <rect
              key={i}
              x={(i * 0.5 * 800) / duration}
              width={(Math.min(0.5, duration - i * 0.5) * 800) / duration}
              y={100 - h}
              height={h}
              fill={
                i * 0.5 < active.end && (i + 1) * 0.5 > active.start
                  ? "#80deda"
                  : "#9484da"
              }
            >
              <title>
                {i * 0.5} s · {dbText(value)}
              </title>
            </rect>
          );
        })}
        {sections.map((s) => (
          <path
            key={s.start}
            d={"M" + (800 * s.start) / duration + " 0v104"}
            stroke="#182537"
            strokeWidth="2"
          />
        ))}
        <path
          d={"M" + (800 * at) / duration + " 0v104"}
          stroke="#ffd48e"
          strokeWidth="3"
        />
      </svg>
      <input
        type="range"
        min={0}
        max={duration - 0.001}
        step={0.001}
        value={at}
        aria-label="Mốc bản phối"
        onChange={(e) => {
          window.dispatchEvent(new Event("stopcoach"));
          move(Number(e.target.value));
        }}
      />
      <div className="tools">
        <button type="button" onClick={() => hear(at)}>
          Nghe tại {at.toFixed(3)} s
        </button>
        <button
          type="button"
          onClick={() => window.dispatchEvent(new Event("stopcoach"))}
        >
          Dừng bản phối
        </button>
        <span>
          {active.name} ·{" "}
          {dbText(curve[Math.min(curve.length - 1, Math.floor(at * 2))])}
        </span>
        <small role="status">{status}</small>
      </div>
      <small>RMS toàn phần và chênh lệch so với phần liền trước</small>
      <div className="sectionLevels">
        {sections.map((s) => (
          <button
            type="button"
            key={s.start}
            aria-pressed={s === active}
            onClick={() => hear(s.start)}
          >
            <b>
              {s.name} · {s.start.toFixed(3)} s
            </b>
            <span>
              {dbText(s.db)}
              {s.delta === null
                ? ""
                : " · " + (s.delta > 0 ? "+" : "") + s.delta.toFixed(2) + " dB"}
            </span>
          </button>
        ))}
      </div>
      {rate > 0 && (
        <StemActivity
          sections={sections}
          rate={rate}
          active={active}
          at={at}
          hear={hear}
          playing={playing}
        />
      )}
    </section>
  );
}
