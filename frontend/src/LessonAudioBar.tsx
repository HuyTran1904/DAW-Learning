import { useEffect, useRef, useState } from "react";
import { Download, Pause, Play } from "lucide-react";

function fmtTime(sec: number): string {
  if (!Number.isFinite(sec) || sec < 0) return "00:00";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export function LessonAudioBar({
  src,
  downloadName,
  label = "Mẫu nghe của bài",
}: {
  src: string;
  downloadName: string;
  label?: string;
}) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [playing, setPlaying] = useState(false);
  const [current, setCurrent] = useState(0);
  const [duration, setDuration] = useState(0);

  useEffect(() => {
    const el = audioRef.current;
    if (!el) return;
    const onPlay = () => setPlaying(true);
    const onPause = () => setPlaying(false);
    const onEnded = () => {
      setPlaying(false);
      setCurrent(0);
    };
    const onTime = () => setCurrent(el.currentTime || 0);
    const onMeta = () => {
      if (Number.isFinite(el.duration)) setDuration(el.duration);
    };
    el.addEventListener("play", onPlay);
    el.addEventListener("pause", onPause);
    el.addEventListener("ended", onEnded);
    el.addEventListener("timeupdate", onTime);
    el.addEventListener("loadedmetadata", onMeta);
    return () => {
      el.removeEventListener("play", onPlay);
      el.removeEventListener("pause", onPause);
      el.removeEventListener("ended", onEnded);
      el.removeEventListener("timeupdate", onTime);
      el.removeEventListener("loadedmetadata", onMeta);
    };
  }, [src]);

  function togglePlay() {
    const el = audioRef.current;
    if (!el) return;
    if (el.paused) {
      void el.play().catch(() => setPlaying(false));
    } else {
      el.pause();
    }
  }

  function seekTo(e: React.MouseEvent<HTMLDivElement>) {
    const el = audioRef.current;
    if (!el || !duration) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const pct = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    el.currentTime = pct * duration;
    setCurrent(el.currentTime);
  }

  const progressPct = duration > 0 ? Math.min(100, (current / duration) * 100) : 0;

  return (
    <div className="calmLessonPlayer" role="group" aria-label={label}>
      {/* Visually hidden native audio backing for zero-raw-UI & E2E playback compatibility */}
      <audio
        ref={audioRef}
        className="srOnlyAudio"
        preload="metadata"
        aria-label={label}
        src={src}
      />

      <button
        type="button"
        className={"calmPlayBtn" + (playing ? " isPlaying" : "")}
        aria-pressed={playing}
        aria-label={playing ? "Tạm dừng mẫu nghe" : "Phát mẫu nghe A/B"}
        onClick={togglePlay}
      >
        {playing ? <Pause aria-hidden="true" /> : <Play aria-hidden="true" />}
        <span>{playing ? "Tạm dừng" : "Nghe mẫu A/B"}</span>
      </button>

      <div
        className="calmScrubTrack"
        role="slider"
        tabIndex={0}
        aria-label="Vị trí phát mẫu"
        aria-valuemin={0}
        aria-valuemax={Math.round(duration)}
        aria-valuenow={Math.round(current)}
        onClick={seekTo}
        onKeyDown={(e) => {
          const el = audioRef.current;
          if (!el || !duration) return;
          if (e.key === "ArrowRight") {
            el.currentTime = Math.min(duration, el.currentTime + 1);
          } else if (e.key === "ArrowLeft") {
            el.currentTime = Math.max(0, el.currentTime - 1);
          }
        }}
      >
        <div className="calmScrubRail">
          <span
            className="calmScrubFill"
            style={{ width: `${progressPct}%` }}
          />
          <span
            className="calmScrubThumb"
            style={{ left: `${progressPct}%` }}
          />
        </div>
      </div>

      <span className="calmTimecode studioMono" aria-hidden="true">
        {fmtTime(current)} / {duration > 0 ? fmtTime(duration) : "00:04"}
      </span>

      <a className="calmWavLink" download={downloadName} href={src}>
        <Download aria-hidden="true" />
        <span>Tải WAV</span>
      </a>
    </div>
  );
}
