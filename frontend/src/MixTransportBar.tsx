import { useLayoutEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { FolderOpen, Loader2, Play, Square, Volume2 } from "lucide-react";
import type { Analysis, Version } from "./models";

interface MixTransportBarProps {
  file?: File;
  src: string;
  data?: Analysis;
  busy: boolean;
  playing: boolean;
  clock: number;
  compareRef: boolean;
  monoCheck: boolean;
  recentVersions: Version[];
  onPickFile: () => void;
  onSelectRecent: (id: string) => void;
  onPlay: () => void;
  onStop: () => void;
  onChangeCompare: (isRef: boolean) => void;
  onToggleMono: () => void;
  onMeasureEnd: () => void;
  onMeasurePrimary: () => void;
}

function formatClock(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) return "00:00.0";
  const mins = Math.floor(seconds / 60);
  const secs = seconds - mins * 60;
  return `${String(mins).padStart(2, "0")}:${secs < 10 ? "0" : ""}${secs.toFixed(1)}`;
}

export function MixTransportBar({
  file,
  src,
  data,
  busy,
  playing,
  clock,
  compareRef,
  monoCheck,
  recentVersions,
  onPickFile,
  onSelectRecent,
  onPlay,
  onStop,
  onChangeCompare,
  onToggleMono,
  onMeasureEnd,
  onMeasurePrimary,
}: MixTransportBarProps) {
  const segRef = useRef<HTMLDivElement>(null);
  const [slider, setSlider] = useState({ left: 3, width: 92 });

  useLayoutEffect(() => {
    const sync = () => {
      const wrap = segRef.current;
      if (!wrap) return;
      const target = wrap.querySelector<HTMLButtonElement>(
        `button[data-mode="${compareRef ? "ref" : "mine"}"]`,
      );
      if (target) {
        setSlider({ left: target.offsetLeft, width: target.offsetWidth });
      }
    };
    sync();
    window.addEventListener("resize", sync);
    return () => window.removeEventListener("resize", sync);
  }, [compareRef]);

  return (
    <header className="mxTransportBar" aria-label="Thanh điều khiển phân tích âm thanh">
      <div className="mxTransLeft">
        <Link className="mxBtnQuiet mxBackLink" to="/studio">
          ← Studio
        </Link>

        <button
          type="button"
          className="mxBtnQuiet mxFileBtn"
          disabled={busy}
          title={file ? file.name : "Chọn tệp WAV, FLAC hoặc MP3"}
          onClick={onPickFile}
        >
          <FolderOpen aria-hidden="true" />
          <span>{file ? file.name.slice(0, 22) : "Chọn tệp WAV / MP3"}</span>
        </button>

        {recentVersions.length > 0 && (
          <select
            className="mxRecentSelect"
            aria-label="Bản đã lưu gần đây"
            defaultValue=""
            onChange={(e) => {
              if (e.target.value) onSelectRecent(e.target.value);
            }}
          >
            <option value="">Bản gần đây ({recentVersions.length})</option>
            {recentVersions.map((v) => (
              <option key={v.id} value={v.id}>
                {v.project} / {v.version}
              </option>
            ))}
          </select>
        )}
      </div>

      <div className="mxTransCenter">
        <button
          type="button"
          className={`mxBtnQuiet mxPlayBtn${playing ? " isPlaying" : ""}`}
          disabled={!src || (!data && !file)}
          title="Phát / Dừng [Space]"
          onClick={playing ? onStop : onPlay}
        >
          {playing ? <Square aria-hidden="true" /> : <Play aria-hidden="true" />}
          <span>{data ? "Nghe đoạn đã đo" : playing ? "Đang phát" : "Phát"}</span>
        </button>

        <button
          type="button"
          className="mxBtnQuiet"
          disabled={!src}
          onClick={onStop}
        >
          Dừng
        </button>

        {/* Sliding-Pill Segmented Control: Bản của tôi | Tham chiếu */}
        <div
          className="mxSegControl"
          role="group"
          aria-label="So sánh bản phối"
          ref={segRef}
        >
          <span
            className="mxSegSlider"
            style={{
              transform: `translateX(${slider.left}px)`,
              width: `${slider.width}px`,
            }}
            aria-hidden="true"
          />
          <button
            type="button"
            data-mode="mine"
            aria-pressed={!compareRef}
            className={!compareRef ? "isActive" : ""}
            title="Bản của tôi [A]"
            onClick={() => onChangeCompare(false)}
          >
            Bản của tôi
          </button>
          <button
            type="button"
            data-mode="ref"
            aria-pressed={compareRef}
            className={compareRef ? "isActive" : ""}
            title="Đường cong tham chiếu [B]"
            onClick={() => onChangeCompare(true)}
          >
            Tham chiếu
          </button>
        </div>

        <button
          type="button"
          className={`mxBtnQuiet mxMonoBtn${monoCheck ? " isActive" : ""}`}
          aria-pressed={monoCheck}
          title="Kiểm tra gộp Mono [M]"
          onClick={onToggleMono}
        >
          <Volume2 aria-hidden="true" />
          <span>Mono Check</span>
        </button>

        <span className="mxClockPill studioMono" aria-hidden="true">
          {formatClock(clock)} / {data ? formatClock(data.total) : "00:00.0"}
        </span>
      </div>

      <div className="mxTransRight">
        {file && (
          <button
            type="button"
            className="mxBtnQuiet"
            disabled={busy}
            onClick={onMeasureEnd}
          >
            Đo 10 giây cuối
          </button>
        )}

        <button
          type="button"
          className="mxBtnChampagne"
          disabled={busy}
          onClick={onMeasurePrimary}
        >
          {busy && <Loader2 className="mxSpinner" aria-hidden="true" />}
          <span>{busy ? "Đang phân tích…" : file ? "Đo âm thanh" : "Phân tích"}</span>
        </button>
      </div>
    </header>
  );
}
