import { useEffect, useRef, useState } from "react";
import type { Project } from "./models";
import { lanes } from "./song";
import { StudioKnob } from "./StudioKnob";
import {
  TRACK_META,
  type StudioMeterSnapshot,
  type StudioTrackId,
  type TrackChannelState,
} from "./studioTypes";

interface StudioSslMixerProps {
  mixer: Project["mixer"];
  rhodesVolume: number;
  rhodesMuted: boolean;
  rhodesSolo: boolean;
  masterGainDb: number;
  trackStates: Record<StudioTrackId, TrackChannelState>;
  meterRef: React.MutableRefObject<StudioMeterSnapshot>;
  onChangeVolume: (laneIdx: number, volume: number) => void;
  onToggleMute: (laneIdx: number) => void;
  onToggleSolo: (laneIdx: number) => void;
  onChangeRhodesVolume: (volume: number) => void;
  onToggleRhodesMute: () => void;
  onToggleRhodesSolo: () => void;
  onChangeMasterDb: (db: number) => void;
  onUpdateTrackFx: (
    track: StudioTrackId,
    patch: Partial<TrackChannelState>,
  ) => void;
}

function volumeToDb(vol: number): string {
  if (vol <= 0) return "-∞";
  const db = 20 * Math.log10(vol / 100);
  const clamped = Math.max(-48, Math.min(0, db));
  return `${clamped >= -0.05 ? "0.0" : clamped.toFixed(1)} dB`;
}

function VerticalFader({
  value,
  min,
  max,
  defaultValue,
  accent,
  label,
  formatTooltip,
  onChange,
}: {
  value: number;
  min: number;
  max: number;
  defaultValue: number;
  accent: string;
  label: string;
  formatTooltip: (v: number) => string;
  onChange: (next: number) => void;
}) {
  const trackRef = useRef<HTMLDivElement>(null);
  const [dragging, setDragging] = useState(false);
  const startYRef = useRef(0);
  const startValRef = useRef(value);
  const pct = Math.max(
    0,
    Math.min(100, ((value - min) / (max - min || 1)) * 100),
  );

  function clampVal(raw: number) {
    return Math.round(Math.max(min, Math.min(max, raw)) * 10) / 10;
  }

  function onPointerDown(e: React.PointerEvent<HTMLDivElement>) {
    e.preventDefault();
    if (e.altKey) {
      onChange(defaultValue);
      return;
    }
    const rect = trackRef.current?.getBoundingClientRect();
    if (!rect || rect.height <= 0) return;

    setDragging(true);
    const prevCursor = document.body.style.cursor;
    const prevSelect = document.body.style.userSelect;
    document.body.style.cursor = "ns-resize";
    document.body.style.userSelect = "none";

    // Jump to clicked point unless Shift is held (fine-tune from current)
    let anchorVal = value;
    if (!e.shiftKey) {
      const norm = 1 - (e.clientY - rect.top) / rect.height;
      anchorVal = clampVal(min + Math.max(0, Math.min(1, norm)) * (max - min));
      onChange(anchorVal);
    }
    startYRef.current = e.clientY;
    startValRef.current = anchorVal;

    const onMove = (ev: PointerEvent) => {
      const dy = startYRef.current - ev.clientY;
      const sensitivity = ev.shiftKey ? rect.height * 5 : rect.height;
      const delta = (dy / Math.max(40, sensitivity)) * (max - min);
      onChange(clampVal(startValRef.current + delta));
    };
    const onUp = () => {
      setDragging(false);
      document.body.style.cursor = prevCursor;
      document.body.style.userSelect = prevSelect;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }

  const latestRef = useRef({ value, min, max, onChange });
  latestRef.current = { value, min, max, onChange };

  useEffect(() => {
    const el = trackRef.current;
    if (!el) return;
    const handleWheel = (e: WheelEvent) => {
      e.preventDefault();
      const { value: v, min: lo, max: hi, onChange: emit } = latestRef.current;
      const dir = e.deltaY < 0 ? 1 : -1;
      const step = (hi - lo) * (e.shiftKey ? 0.006 : 0.025);
      const next = Math.round(Math.max(lo, Math.min(hi, v + dir * step)) * 10) / 10;
      emit(next);
    };
    el.addEventListener("wheel", handleWheel, { passive: false });
    return () => el.removeEventListener("wheel", handleWheel);
  }, []);

  return (
    <div
      ref={trackRef}
      className={`stFaderSlot${dragging ? " isDragging" : ""}`}
      role="slider"
      tabIndex={0}
      aria-label={label}
      aria-valuemin={min}
      aria-valuemax={max}
      aria-valuenow={value}
      aria-valuetext={formatTooltip(value)}
      title={`${label} (Kéo dọc · Shift tinh chỉnh 1/5 · Nháy đúp / Alt+Click về 0.0 dB)`}
      onPointerDown={onPointerDown}
      onDoubleClick={() => onChange(defaultValue)}
      onKeyDown={(e) => {
        const mult = e.shiftKey ? 0.008 : 0.04;
        if (e.key === "ArrowUp") {
          e.preventDefault();
          onChange(clampVal(value + (max - min) * mult));
        } else if (e.key === "ArrowDown") {
          e.preventDefault();
          onChange(clampVal(value - (max - min) * mult));
        }
      }}
    >
      {dragging && (
        <span className="stFaderTooltip studioMono" role="tooltip">
          {formatTooltip(value)}
        </span>
      )}
      <div className="stFaderGroove" aria-hidden="true" />
      <div className="stFaderCap" style={{ bottom: `calc(${pct}% - 12px)` }}>
        <i className="stFaderLine" style={{ background: accent }} />
      </div>
    </div>
  );
}

export function StudioSslMixer({
  mixer,
  rhodesVolume,
  rhodesMuted,
  rhodesSolo,
  masterGainDb,
  trackStates,
  meterRef,
  onChangeVolume,
  onToggleMute,
  onToggleSolo,
  onChangeRhodesVolume,
  onToggleRhodesMute,
  onToggleRhodesSolo,
  onChangeMasterDb,
  onUpdateTrackFx,
}: StudioSslMixerProps) {
  const meterCanvasRefs = useRef<(HTMLCanvasElement | null)[]>([]);

  // 60fps 24-segment stereo LED meters with Peak-Hold
  useEffect(() => {
    let raf = 0;
    const smoothL = [0, 0, 0, 0, 0, 0];
    const smoothR = [0, 0, 0, 0, 0, 0];
    const peakHoldL = [0, 0, 0, 0, 0, 0];
    const peakHoldR = [0, 0, 0, 0, 0, 0];

    const tick = () => {
      const m = meterRef.current;
      const vols = [
        mixer[0]?.mute ? 0 : (mixer[0]?.volume ?? 80) / 100,
        mixer[1]?.mute ? 0 : (mixer[1]?.volume ?? 80) / 100,
        mixer[2]?.mute ? 0 : (mixer[2]?.volume ?? 80) / 100,
        mixer[3]?.mute ? 0 : (mixer[3]?.volume ?? 80) / 100,
        rhodesMuted ? 0 : rhodesVolume / 100,
        Math.pow(10, masterGainDb / 20),
      ];

      for (let ch = 0; ch < 6; ch++) {
        const rawL =
          ch === 5
            ? m.playing
              ? m.peakL * vols[5]
              : 0
            : m.playing
              ? m.laneLevels[ch] * vols[ch]
              : 0;
        const rawR =
          ch === 5
            ? m.playing
              ? m.peakR * vols[5]
              : 0
            : m.playing
              ? m.laneLevels[ch] * vols[ch] * 0.94
              : 0;

        smoothL[ch] =
          rawL > smoothL[ch]
            ? smoothL[ch] + (rawL - smoothL[ch]) * 0.55
            : smoothL[ch] * 0.85;
        smoothR[ch] =
          rawR > smoothR[ch]
            ? smoothR[ch] + (rawR - smoothR[ch]) * 0.55
            : smoothR[ch] * 0.85;

        peakHoldL[ch] = Math.max(smoothL[ch], peakHoldL[ch] * 0.985);
        peakHoldR[ch] = Math.max(smoothR[ch], peakHoldR[ch] * 0.985);

        const canvas = meterCanvasRefs.current[ch];
        if (!canvas) continue;
        const rect = canvas.getBoundingClientRect();
        if (rect.width < 4 || rect.height < 20) continue;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const bw = Math.round(rect.width * dpr);
        const bh = Math.round(rect.height * dpr);
        if (canvas.width !== bw || canvas.height !== bh) {
          canvas.width = bw;
          canvas.height = bh;
        }
        const ctx = canvas.getContext("2d");
        if (!ctx) continue;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, rect.width, rect.height);

        const segs = 24;
        const gapY = 1.6;
        const segH = (rect.height - (segs - 1) * gapY) / segs;
        const colW = (rect.width - 2) / 2;

        const drawCol = (x: number, level: number, hold: number) => {
          const litCount = Math.round(Math.min(1, level) * segs);
          const holdIdx = Math.min(
            segs - 1,
            Math.floor(Math.min(1, hold) * segs),
          );
          for (let s = 0; s < segs; s++) {
            const y = rect.height - (s + 1) * segH - s * gapY;
            const isLit = s < litCount;
            const isHold = hold > 0.04 && s === holdIdx;
            const zoneColor =
              s >= 21 ? "#EF4444" : s >= 16 ? "#F59E0B" : "#34D399";
            ctx.fillStyle =
              isLit || isHold ? zoneColor : "rgba(255, 255, 255, 0.06)";
            ctx.fillRect(x, y, colW, Math.max(1.5, segH));
          }
        };

        drawCol(0, smoothL[ch], peakHoldL[ch]);
        drawCol(colW + 2, smoothR[ch], peakHoldR[ch]);
      }

      raf = requestAnimationFrame(tick);
    };

    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [meterRef, mixer, rhodesMuted, rhodesVolume, masterGainDb]);

  const channels: {
    id: StudioTrackId;
    num: string;
    name: string;
    color: string;
    volume: number;
    mute: boolean;
    solo: boolean;
  }[] = [
    ...lanes.map((lane, i) => ({
      id: lane as StudioTrackId,
      num: `0${i + 1}`,
      name: TRACK_META[lane].name,
      color: TRACK_META[lane].color,
      volume: mixer[i]?.volume ?? 80,
      mute: Boolean(mixer[i]?.mute),
      solo: Boolean(mixer[i]?.solo),
    })),
    {
      id: "Rhodes",
      num: "05",
      name: "Rhodes",
      color: TRACK_META.Rhodes.color,
      volume: rhodesVolume,
      mute: rhodesMuted,
      solo: rhodesSolo,
    },
  ];

  return (
    <div className="stSslMixer" aria-label="SSL Console Mixer 6 kênh">
      {channels.map((ch, idx) => {
        const fx = trackStates[ch.id];
        return (
          <div key={ch.id} className="stSslStrip">
            <i className="stScrew tl" aria-hidden="true" />
            <i className="stScrew tr" aria-hidden="true" />
            <i className="stScrew bl" aria-hidden="true" />
            <i className="stScrew br" aria-hidden="true" />

            <div className="stSslStripHead">
              <span className="stSslNum studioMono">{ch.num}</span>
              <strong className="stSslName">{ch.name}</strong>
              <i
                className="stSslDot"
                style={{ background: ch.color }}
                aria-hidden="true"
              />
            </div>

            <div className="stSslKnobsRow">
              <StudioKnob
                label="HI"
                value={fx.hi}
                min={-12}
                max={12}
                defaultValue={0}
                bipolar
                size="sm"
                accent="#38BDF8"
                unit="dB"
                onChange={(v) => onUpdateTrackFx(ch.id, { hi: v })}
              />
              <StudioKnob
                label="MID"
                value={fx.mid}
                min={-12}
                max={12}
                defaultValue={0}
                bipolar
                size="sm"
                accent="#E5C17A"
                unit="dB"
                onChange={(v) => onUpdateTrackFx(ch.id, { mid: v })}
              />
              <StudioKnob
                label="PAN"
                value={fx.pan}
                min={-50}
                max={50}
                defaultValue={0}
                bipolar
                size="sm"
                accent="#9CA6B8"
                formatValue={(v) =>
                  v === 0
                    ? "C"
                    : v < 0
                      ? `L${Math.abs(Math.round(v))}`
                      : `R${Math.round(v)}`
                }
                onChange={(v) => onUpdateTrackFx(ch.id, { pan: v })}
              />
            </div>

            <div className="stSslBtnRow">
              <button
                type="button"
                className={`stSslLedBtn isMute${ch.mute ? " isLit" : ""}`}
                aria-label={`Mixer Mute ${ch.id}`}
                aria-pressed={ch.mute}
                onClick={() =>
                  idx < 4 ? onToggleMute(idx) : onToggleRhodesMute()
                }
              >
                M
              </button>
              <button
                type="button"
                className={`stSslLedBtn isSolo${ch.solo ? " isLit" : ""}`}
                aria-label={`Solo ${ch.id}`}
                aria-pressed={ch.solo}
                onClick={() =>
                  idx < 4 ? onToggleSolo(idx) : onToggleRhodesSolo()
                }
              >
                S
              </button>
              <button
                type="button"
                className={`stSslLedBtn isEq${fx.eqOn ? " isLit" : ""}`}
                aria-label={`EQ ${ch.id}`}
                aria-pressed={fx.eqOn}
                onClick={() => onUpdateTrackFx(ch.id, { eqOn: !fx.eqOn })}
              >
                EQ
              </button>
            </div>

            <div className="stSslFaderSection">
              <div className="stSslScale studioMono" aria-hidden="true">
                <span>+6</span>
                <span>0</span>
                <span>-6</span>
                <span>-12</span>
                <span>-24</span>
                <span>-∞</span>
              </div>

              <VerticalFader
                value={ch.volume}
                min={0}
                max={100}
                defaultValue={100}
                accent={ch.color}
                label={`Âm lượng ${ch.name}`}
                formatTooltip={volumeToDb}
                onChange={(v) =>
                  idx < 4
                    ? onChangeVolume(idx, Math.round(v))
                    : onChangeRhodesVolume(Math.round(v))
                }
              />

              <div className="stSslMeterBox">
                <canvas
                  ref={(el) => {
                    meterCanvasRefs.current[idx] = el;
                  }}
                  aria-hidden="true"
                />
              </div>
            </div>

            <div className="stSslReadout studioMono">
              {ch.mute ? "MUTE" : volumeToDb(ch.volume)}
            </div>
          </div>
        );
      })}

      {/* 6th Strip: MASTER BUS */}
      <div className="stSslStrip isMaster">
        <i className="stScrew tl" aria-hidden="true" />
        <i className="stScrew tr" aria-hidden="true" />
        <i className="stScrew bl" aria-hidden="true" />
        <i className="stScrew br" aria-hidden="true" />

        <div className="stSslStripHead">
          <span className="stSslNum studioMono isGold">MST</span>
          <strong className="stSslName">MASTER BUS</strong>
        </div>

        <div className="stMasterBusBadge studioMono">
          <span>G-BUS COMP</span>
          <small>24-BIT · 48k</small>
        </div>

        <div className="stSslFaderSection">
          <div className="stSslScale studioMono" aria-hidden="true">
            <span>+6</span>
            <span>0</span>
            <span>-6</span>
            <span>-12</span>
            <span>-24</span>
            <span>-∞</span>
          </div>

          <VerticalFader
            value={masterGainDb}
            min={-24}
            max={6}
            defaultValue={0}
            accent="#E5C17A"
            label="Master Bus Gain"
            formatTooltip={(v) => `${v >= 0 ? "+" : ""}${v.toFixed(1)} dB`}
            onChange={(v) => onChangeMasterDb(Math.round(v * 10) / 10)}
          />

          <div className="stSslMeterBox isMasterMeter">
            <canvas
              ref={(el) => {
                meterCanvasRefs.current[5] = el;
              }}
              aria-hidden="true"
            />
          </div>
        </div>

        <div className="stSslReadout studioMono isGold">
          {`${masterGainDb >= 0 ? "+" : ""}${masterGainDb.toFixed(1)} dB`}
        </div>
      </div>
    </div>
  );
}
