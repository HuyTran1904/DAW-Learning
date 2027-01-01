import { useEffect, useRef, useState } from "react";
import type { Trial } from "./models";

export interface DeckPreview {
  peaks: number[];
  duration: number;
  lufs: number | null;
}

interface CompareDualDecksCardProps {
  fileA?: File;
  fileB?: File;
  previewA?: DeckPreview;
  previewB?: DeckPreview;
  startA: number;
  startB: number;
  loopLength: number;
  metric: Trial["metric"];
  matchLoudness: boolean;
  compDb: number | null;
  busy: boolean;
  playingSource?: "A" | "B" | "X";
  playProgressRef: React.MutableRefObject<number>;
  onSelectFile: (slot: 0 | 1, file?: File) => void;
  onChangeStart: (slot: 0 | 1, next: number) => void;
  onChangeLoopLength: (sec: number) => void;
  onChangeMetric: (m: Trial["metric"]) => void;
  onToggleMatch: () => void;
}

const LOOP_PRESETS = [2, 4, 8] as const;

function DeckWaveformCanvas({
  slot,
  preview,
  startSec,
  loopLength,
  accent,
  isPlaying,
  playProgressRef,
  onPickTime,
}: {
  slot: 0 | 1;
  preview?: DeckPreview;
  startSec: number;
  loopLength: number;
  accent: string;
  isPlaying: boolean;
  playProgressRef: React.MutableRefObject<number>;
  onPickTime: (sec: number) => void;
}) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    let raf = 0;
    const draw = () => {
      const canvas = canvasRef.current;
      if (canvas) {
        const rect = canvas.getBoundingClientRect();
        if (rect.width > 24 && rect.height > 20) {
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
            const mid = h / 2;

            ctx.clearRect(0, 0, w, h);

            // Subtle baseline
            ctx.strokeStyle = "rgba(255, 255, 255, 0.045)";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(0, mid + 0.5);
            ctx.lineTo(w, mid + 0.5);
            ctx.stroke();

            const barCount = Math.max(44, Math.floor(w / 5));
            const gap = w / barCount;
            const barW = Math.max(1.8, gap - 2.2);

            if (preview && preview.peaks.length > 0 && preview.duration > 0) {
              const selStartX = Math.max(
                0,
                Math.min(w, (startSec / preview.duration) * w),
              );
              const selEndX = Math.max(
                selStartX + 4,
                Math.min(w, ((startSec + loopLength) / preview.duration) * w),
              );

              // Loop slice highlight window
              ctx.fillStyle = `${accent}18`;
              ctx.fillRect(selStartX, 3, selEndX - selStartX, h - 6);
              ctx.strokeStyle = `${accent}66`;
              ctx.lineWidth = 1;
              ctx.strokeRect(
                selStartX + 0.5,
                3.5,
                Math.max(2, selEndX - selStartX - 1),
                h - 7,
              );

              // Rounded real waveform bars
              for (let i = 0; i < barCount; i++) {
                const idx = Math.min(
                  preview.peaks.length - 1,
                  Math.floor((i / barCount) * preview.peaks.length),
                );
                const amp = Math.max(0.06, Math.min(1, preview.peaks[idx]));
                const bhPx = Math.max(3, amp * (h * 0.78));
                const bx = i * gap + (gap - barW) / 2;
                const inside = bx >= selStartX && bx <= selEndX;
                ctx.fillStyle = inside
                  ? accent
                  : "rgba(143, 152, 168, 0.24)";
                ctx.beginPath();
                ctx.roundRect(bx, mid - bhPx / 2, barW, bhPx, barW / 2);
                ctx.fill();
              }

              // 60fps smooth playhead inside selected loop slice
              if (isPlaying) {
                const prog = Math.max(0, Math.min(1, playProgressRef.current));
                const px = selStartX + prog * (selEndX - selStartX);
                ctx.strokeStyle = "#E5C17A";
                ctx.lineWidth = 1.6;
                ctx.beginPath();
                ctx.moveTo(px, 2);
                ctx.lineTo(px, h - 2);
                ctx.stroke();
              }
            } else {
              // Calm decorative standby silhouette (strictly visual empty-state cue)
              for (let i = 0; i < barCount; i++) {
                const t = i / barCount;
                const env =
                  Math.sin(t * Math.PI) *
                  (0.28 + 0.35 * Math.abs(Math.sin(t * 24 + slot * 1.4)));
                const bhPx = Math.max(3, env * (h * 0.62));
                const bx = i * gap + (gap - barW) / 2;
                ctx.fillStyle = "rgba(143, 152, 168, 0.14)";
                ctx.beginPath();
                ctx.roundRect(bx, mid - bhPx / 2, barW, bhPx, barW / 2);
                ctx.fill();
              }
            }
          }
        }
      }
      if (isPlaying) {
        raf = requestAnimationFrame(draw);
      }
    };
    raf = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(raf);
  }, [preview, startSec, loopLength, accent, isPlaying, playProgressRef, slot]);

  function handleClick(e: React.MouseEvent<HTMLCanvasElement>) {
    if (!preview || preview.duration <= 0) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / (rect.width || 1)));
    const maxStart = Math.max(0, preview.duration - loopLength);
    const nextSec = Math.min(maxStart, Math.round(ratio * preview.duration * 10) / 10);
    onPickTime(nextSec);
  }

  return (
    <canvas
      ref={canvasRef}
      className={`cmpWaveCanvas${preview ? " isLoaded" : ""}`}
      aria-label={`Sóng âm thanh Bản ${slot === 0 ? "A" : "B"}`}
      onClick={handleClick}
    />
  );
}

export function CompareDualDecksCard({
  fileA,
  fileB,
  previewA,
  previewB,
  startA,
  startB,
  loopLength,
  metric,
  matchLoudness,
  compDb,
  busy,
  playingSource,
  playProgressRef,
  onSelectFile,
  onChangeStart,
  onChangeLoopLength,
  onChangeMetric,
  onToggleMatch,
}: CompareDualDecksCardProps) {
  const inputARef = useRef<HTMLInputElement>(null);
  const inputBRef = useRef<HTMLInputElement>(null);
  const [dragSlot, setDragSlot] = useState<0 | 1 | null>(null);

  const decks = [
    {
      slot: 0 as const,
      letter: "A",
      dotClass: "isA",
      accent: "#60A5FA",
      file: fileA,
      preview: previewA,
      start: startA,
      hint: "Bấm vào sóng để chọn đoạn",
      inputRef: inputARef,
    },
    {
      slot: 1 as const,
      letter: "B",
      dotClass: "isB",
      accent: "#C4B5FD",
      file: fileB,
      preview: previewB,
      start: startB,
      hint: "Đổi đúng 1 thông số để dễ nghe",
      inputRef: inputBRef,
    },
  ];

  function handleDrop(slot: 0 | 1, e: React.DragEvent) {
    e.preventDefault();
    setDragSlot(null);
    if (busy) return;
    const f = e.dataTransfer.files?.[0];
    if (f && /\.(wav|mp3|flac)$/i.test(f.name)) {
      onSelectFile(slot, f);
    }
  }

  return (
    <section
      className="calm-card cmpDecksCard"
      aria-label="Nạp hai bản âm thanh A và B"
    >
      <div className="cmpDecksGrid">
        {decks.map((d) => {
          const isPlayingThis =
            playingSource === d.letter || playingSource === "X";
          const maxStart = d.preview
            ? Math.max(0, Number((d.preview.duration - 0.5).toFixed(1)))
            : 600;
          return (
            <div
              key={d.letter}
              className={`deck-well cmpDeckWell${dragSlot === d.slot ? " isDragOver" : ""}`}
              onDragOver={(e) => {
                e.preventDefault();
                if (dragSlot !== d.slot) setDragSlot(d.slot);
              }}
              onDragLeave={(e) => {
                if (e.currentTarget === e.target) setDragSlot(null);
              }}
              onDrop={(e) => handleDrop(d.slot, e)}
            >
              {/* Hidden native input preserving nth(0) / nth(1) E2E file contracts */}
              <input
                ref={d.inputRef}
                className="cmpSrFile"
                type="file"
                accept=".wav,.flac,.mp3"
                aria-label={`Tệp ${d.letter}`}
                disabled={busy}
                onChange={(e) => {
                  onSelectFile(d.slot, e.target.files?.[0]);
                }}
              />

              <div className="cmpDeckHead">
                <div className="cmpDeckIdentity">
                  <span className={`cmpDot ${d.dotClass}`} aria-hidden="true" />
                  <strong>Bản {d.letter}</strong>
                  <span className="cmpDeckFileName" title={d.file?.name}>
                    {d.file ? d.file.name : "Chưa chọn tệp"}
                  </span>
                </div>

                <div className="cmpDeckHeadRight">
                  <span className="cmpDeckLufs studioMono">
                    {d.preview?.lufs != null
                      ? `${d.preview.lufs.toFixed(1)} dB`
                      : "—"}
                  </span>
                  <button
                    type="button"
                    className="cmpPickBtn"
                    disabled={busy}
                    onClick={() => d.inputRef.current?.click()}
                  >
                    Chọn tệp
                  </button>
                </div>
              </div>

              <div
                className="cmpWaveBox"
                role={!d.file ? "button" : undefined}
                tabIndex={!d.file ? 0 : undefined}
                onClick={() => {
                  if (!d.file && !busy) d.inputRef.current?.click();
                }}
                onKeyDown={(e) => {
                  if (!d.file && (e.key === "Enter" || e.key === " ")) {
                    e.preventDefault();
                    d.inputRef.current?.click();
                  }
                }}
              >
                <DeckWaveformCanvas
                  slot={d.slot}
                  preview={d.preview}
                  startSec={d.start}
                  loopLength={loopLength}
                  accent={d.accent}
                  isPlaying={isPlayingThis}
                  playProgressRef={playProgressRef}
                  onPickTime={(sec) => onChangeStart(d.slot, sec)}
                />
                {!d.file && (
                  <div className="cmpWaveEmptyOverlay">
                    <strong>Kéo thả hoặc bấm chọn Bản {d.letter}</strong>
                    <span className="studioMono">WAV · MP3 · FLAC</span>
                  </div>
                )}
              </div>

              <div className="cmpDeckFoot">
                <span className="cmpDeckHint">{d.hint}</span>
                <div className="cmpCueStepper">
                  <span className="cmpCueLbl">Mốc</span>
                  <button
                    type="button"
                    className="cmpStepBtn"
                    aria-label={`Giảm mốc Bản ${d.letter}`}
                    disabled={busy || d.start <= 0}
                    onClick={() =>
                      onChangeStart(
                        d.slot,
                        Math.max(0, Math.round((d.start - 0.5) * 10) / 10),
                      )
                    }
                  >
                    −
                  </button>
                  <input
                    type="number"
                    className={`cmpCueInput studioMono ${d.dotClass}`}
                    aria-label={`Mốc ${d.letter} (giây)`}
                    min={0}
                    max={maxStart}
                    step={0.1}
                    disabled={busy}
                    value={d.start}
                    onChange={(e) =>
                      onChangeStart(d.slot, Math.max(0, Number(e.target.value) || 0))
                    }
                  />
                  <button
                    type="button"
                    className="cmpStepBtn"
                    aria-label={`Tăng mốc Bản ${d.letter}`}
                    disabled={busy}
                    onClick={() =>
                      onChangeStart(
                        d.slot,
                        Math.min(maxStart, Math.round((d.start + 0.5) * 10) / 10),
                      )
                    }
                  >
                    +
                  </button>
                  <span className="cmpCueUnit studioMono">s</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Integrated Settings Strip at the footer of Card 1 */}
      <div className="cmpSettingsStrip">
        <div className="cmpSettingGroup">
          <span className="cmpSettingLbl">Đoạn lặp</span>
          <div className="cmpLoopPills" role="group" aria-label="Độ dài đoạn lặp">
            {LOOP_PRESETS.map((sec) => (
              <button
                key={sec}
                type="button"
                aria-pressed={loopLength === sec}
                className={loopLength === sec ? "isActive studioMono" : "studioMono"}
                disabled={busy}
                onClick={() => onChangeLoopLength(sec)}
              >
                {sec}s
              </button>
            ))}
          </div>
        </div>

        <label className="cmpSettingGroup cmpMetricField">
          <span className="cmpSettingLbl">Nghe theo</span>
          <select
            className="cmpMetricSelect"
            value={metric}
            disabled={busy}
            onChange={(e) => onChangeMetric(e.target.value as Trial["metric"])}
          >
            <option value="rms">Tương phản động</option>
            <option value="bass">Cân bằng phổ tần</option>
            <option value="side">Độ rộng stereo</option>
            <option value="crest">Độ sắc transient</option>
          </select>
        </label>

        <div className="cmpSettingGroup cmpLoudnessGroup">
          <button
            type="button"
            role="switch"
            aria-checked={matchLoudness}
            className={`cmpToggleSwitch${matchLoudness ? " isOn" : ""}`}
            disabled={busy}
            title="Bật/tắt cân âm lượng tự động [L]"
            onClick={onToggleMatch}
          >
            <span className="cmpToggleThumb" aria-hidden="true" />
          </button>
          <span
            className="cmpToggleLabel"
            onClick={() => {
              if (!busy) onToggleMatch();
            }}
          >
            Cân âm lượng tự động
          </span>
          <span className="cmpCompReadout studioMono">
            {matchLoudness
              ? compDb !== null
                ? `Bù ${compDb >= 0 ? "+" : ""}${compDb.toFixed(1)} dB`
                : "Bù 0.0 dB"
              : "Tắt"}
          </span>
        </div>
      </div>
    </section>
  );
}
