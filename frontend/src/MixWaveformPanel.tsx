import { useEffect, useRef } from "react";
import type { Analysis } from "./models";

interface MixWaveformPanelProps {
  data?: Analysis;
  file?: File;
  playing: boolean;
  audioRef: React.RefObject<HTMLAudioElement | null>;
  onSeek: (seconds: number) => void;
}

export function MixWaveformPanel({
  data,
  file,
  playing,
  audioRef,
  onSeek,
}: MixWaveformPanelProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    let raf = 0;
    const render = () => {
      const canvas = canvasRef.current;
      if (canvas) {
        const rect = canvas.getBoundingClientRect();
        if (rect.width > 40 && rect.height > 24) {
          const dpr = Math.min(window.devicePixelRatio || 1, 2);
          const bw = Math.round(rect.width * dpr);
          const bh = Math.round(rect.height * dpr);
          if (canvas.width !== bw || canvas.height !== bh) {
            canvas.width = bw;
            canvas.height = bh;
          }
          const ctx = canvas.getContext("2d");
          if (ctx) {
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            const w = rect.width;
            const h = rect.height;
            const midY = h / 2;

            ctx.fillStyle = "#090B10";
            ctx.fillRect(0, 0, w, h);

            // Subtle center & quarter guidelines
            ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(0, midY + 0.5);
            ctx.lineTo(w, midY + 0.5);
            ctx.stroke();

            for (let q = 1; q < 4; q++) {
              const gx = Math.round((w * q) / 4) + 0.5;
              ctx.beginPath();
              ctx.moveTo(gx, 6);
              ctx.lineTo(gx, h - 6);
              ctx.stroke();
            }

            // Compute live normalized playhead directly from audio element (60fps, zero React setState!)
            const el = audioRef.current;
            let progress = -1;
            if (el && data && data.duration > 0) {
              progress = Math.max(
                0,
                Math.min(1, (el.currentTime - data.start) / data.duration),
              );
            } else if (el && el.duration > 0 && Number.isFinite(el.duration)) {
              progress = Math.max(0, Math.min(1, el.currentTime / el.duration));
            }

            // Draw real envelope waveform
            const env = data?.envelope ?? [];
            if (env.length > 2) {
              const peakMax = Math.max(0.05, ...env);
              const bars = Math.min(env.length, Math.floor(w / 3));
              const step = env.length / bars;
              const barW = Math.max(1.5, w / bars - 1);

              for (let i = 0; i < bars; i++) {
                const idx = Math.min(env.length - 1, Math.floor(i * step));
                const amp = Math.min(1, env[idx] / peakMax);
                const bhPx = Math.max(2, amp * (h * 0.42));
                const bx = (i / bars) * w;
                const played = progress >= 0 && i / bars <= progress;
                ctx.fillStyle = played
                  ? "rgba(229, 193, 122, 0.85)"
                  : "rgba(56, 189, 248, 0.45)";
                ctx.fillRect(bx, midY - bhPx, barW, bhPx * 2);
              }
            } else {
              // Calm standby center waveform hint
              ctx.fillStyle = "rgba(143, 152, 168, 0.25)";
              ctx.font = "500 11px 'Be Vietnam Pro', sans-serif";
              ctx.textAlign = "center";
              ctx.fillText(
                file
                  ? "Bấm Đo âm thanh để hiển thị dạng sóng chi tiết"
                  : "Dạng sóng sẽ hiển thị sau khi nạp và đo tệp âm thanh",
                w / 2,
                midY - 8,
              );
            }

            // Smooth 60fps Champagne Playhead
            if (progress >= 0) {
              const px = Math.round(progress * w) + 0.5;
              ctx.strokeStyle = "#E5C17A";
              ctx.lineWidth = 1.6;
              ctx.beginPath();
              ctx.moveTo(px, 0);
              ctx.lineTo(px, h);
              ctx.stroke();

              ctx.fillStyle = "#E5C17A";
              ctx.beginPath();
              ctx.moveTo(px - 4.5, 0);
              ctx.lineTo(px + 4.5, 0);
              ctx.lineTo(px, 6.5);
              ctx.closePath();
              ctx.fill();
            }
          }
        }
      }
      if (playing) {
        raf = requestAnimationFrame(render);
      }
    };

    raf = requestAnimationFrame(render);
    return () => cancelAnimationFrame(raf);
  }, [data, file, playing, audioRef]);

  function handleCanvasClick(e: React.MouseEvent<HTMLCanvasElement>) {
    const canvas = canvasRef.current;
    const el = audioRef.current;
    if (!canvas || !el) return;
    const rect = canvas.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / (rect.width || 1)));
    if (data && data.duration > 0) {
      onSeek(data.start + ratio * data.duration);
    } else if (el.duration > 0 && Number.isFinite(el.duration)) {
      onSeek(ratio * el.duration);
    }
  }

  return (
    <section
      className="calm-card mxWaveformCard"
      aria-label="Waveform biên độ theo thời gian"
    >
      <div className="mxPanelHead isCompact">
        <div className="mxPanelHeadLeft">
          <h2>Waveform · Biên độ theo thời gian</h2>
          {data && (
            <span className="mxWaveRangePill studioMono">
              {data.start.toFixed(3)}–{(data.start + data.duration).toFixed(3)} s
              {" / "}
              {data.total.toFixed(3)} s
            </span>
          )}
        </div>
        <span className="mxSpecCaption">
          {data ? "Click lên sóng để tua nhanh" : "Sẵn sàng đo biên độ"}
        </span>
      </div>

      <div className="mxWaveCanvasWrap">
        <canvas
          ref={canvasRef}
          className={data || file ? "isClickable" : ""}
          aria-label="Dạng sóng biên độ âm thanh — bấm để tua"
          onClick={handleCanvasClick}
        />
      </div>
    </section>
  );
}
