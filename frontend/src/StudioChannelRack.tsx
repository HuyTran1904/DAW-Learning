import { useEffect, useRef } from "react";
import type { Score } from "./models";
import { lanes } from "./song";
import { StudioKnob } from "./StudioKnob";
import {
  TRACK_META,
  type StudioMeterSnapshot,
  type StudioTrackId,
  type TrackChannelState,
} from "./studioTypes";

interface StudioChannelRackProps {
  score: Score;
  mode: "PAT" | "SONG";
  selectedTrack: StudioTrackId;
  trackState: TrackChannelState;
  meterRef: React.MutableRefObject<StudioMeterSnapshot>;
  onSelectTrack: (track: StudioTrackId) => void;
  onAuditionTrack: (laneIndex: number) => void;
  onSetStep: (laneIndex: number, stepIndex: number, enable: boolean) => void;
  onUpdateTrackFx: (
    track: StudioTrackId,
    patch: Partial<TrackChannelState>,
  ) => void;
}

const STEP_HEADERS = [
  "P1",
  "2",
  "3",
  "4",
  "P2",
  "6",
  "7",
  "8",
  "P3",
  "10",
  "11",
  "12",
  "P4",
  "14",
  "15",
  "16",
];

export function StudioChannelRack({
  score,
  mode,
  selectedTrack,
  trackState,
  meterRef,
  onSelectTrack,
  onAuditionTrack,
  onSetStep,
  onUpdateTrackFx,
}: StudioChannelRackProps) {
  const gridRef = useRef<HTMLDivElement>(null);
  const dragStrokeRef = useRef<{
    laneIdx: number;
    enable: boolean;
    visited: Set<number>;
  } | null>(null);

  useEffect(() => {
    const endStroke = () => {
      dragStrokeRef.current = null;
    };
    window.addEventListener("pointerup", endStroke);
    return () => window.removeEventListener("pointerup", endStroke);
  }, []);

  // 60fps step playhead highlight via DOM data-attribute (zero React re-renders)
  useEffect(() => {
    let raf = 0;
    let lastStep = -1;
    const tick = () => {
      const m = meterRef.current;
      const stepIdx = m.playing
        ? Math.floor(((m.position * (mode === "SONG" ? 4 : 1)) % 1) * 16)
        : -1;
      if (stepIdx !== lastStep && gridRef.current) {
        lastStep = stepIdx;
        if (stepIdx >= 0) {
          gridRef.current.dataset.playStep = String(stepIdx);
        } else {
          delete gridRef.current.dataset.playStep;
        }
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [meterRef, mode]);

  const trackMeta = TRACK_META[selectedTrack];
  const trackNum =
    selectedTrack === "Kick"
      ? "01"
      : selectedTrack === "Clap"
        ? "02"
        : selectedTrack === "HiHat"
          ? "03"
          : selectedTrack === "Bass"
            ? "04"
            : "05";

  return (
    <div className="stChannelRack">
      {/* Synth & Tone Control Strip for Selected Track */}
      <div className="stSynthStrip">
        <div className="stSynthStripLeft">
          <span className="stSynthEyebrow studioMono">TRACK ĐANG CHỌN</span>
          <span
            className="stSelectedTrackPill studioMono"
            style={{
              borderColor: `${trackMeta.color}55`,
              color: trackMeta.color,
            }}
          >
            {trackNum} · {trackMeta.name}
          </span>
          <span className="stSynthHint">
            Kéo trái vẽ bước · Kéo phải xóa bước · Shift+Kéo núm để tinh chỉnh mịn
          </span>
        </div>

        <div className="stSynthKnobs">
          <StudioKnob
            label="DRIVE"
            value={trackState.drive}
            min={0}
            max={100}
            defaultValue={14}
            unit="%"
            size="sm"
            accent="#E5C17A"
            onChange={(v) => onUpdateTrackFx(selectedTrack, { drive: v })}
          />
          <StudioKnob
            label="FILTER"
            value={trackState.filter}
            min={0}
            max={100}
            defaultValue={78}
            unit="%"
            size="sm"
            accent="#38BDF8"
            onChange={(v) => onUpdateTrackFx(selectedTrack, { filter: v })}
          />
          <StudioKnob
            label="TONE"
            value={trackState.tone}
            min={0}
            max={100}
            defaultValue={60}
            unit="%"
            size="sm"
            accent="#F59E0B"
            onChange={(v) => onUpdateTrackFx(selectedTrack, { tone: v })}
          />
          <StudioKnob
            label="REVERB"
            value={trackState.reverb}
            min={0}
            max={100}
            defaultValue={20}
            unit="%"
            size="sm"
            accent="#34D399"
            onChange={(v) => onUpdateTrackFx(selectedTrack, { reverb: v })}
          />
        </div>
      </div>

      {/* 16-Step Silicone Pad Matrix */}
      <div
        className="stStepMatrix"
        ref={gridRef}
        onContextMenu={(e) => e.preventDefault()}
      >
        <div className="stStepHeaderRow">
          <span className="stStepCorner studioMono">BƯỚC 1–16</span>
          {STEP_HEADERS.map((lbl, idx) => (
            <span
              key={idx}
              className={`stStepColNum studioMono${idx % 4 === 0 ? " isDownbeat" : ""}`}
            >
              {lbl}
            </span>
          ))}
        </div>

        <div className="stStepRows">
          {lanes.map((lane, laneIdx) => {
            const meta = TRACK_META[lane];
            const isSel = selectedTrack === lane;
            return (
              <div
                key={lane}
                className={`stStepRow${isSel ? " isSelected" : ""}`}
              >
                <button
                  type="button"
                  className={`stStepTrackBtn${isSel ? " isSelected" : ""}`}
                  style={
                    isSel ? { borderColor: `${meta.color}70` } : undefined
                  }
                  title={`Chọn và nghe thử tiếng ${meta.name}`}
                  onClick={() => {
                    onSelectTrack(lane);
                    onAuditionTrack(laneIdx);
                  }}
                >
                  <i
                    className="stStepTrackDot"
                    style={{ background: meta.color }}
                    aria-hidden="true"
                  />
                  <span>{meta.name}</span>
                </button>

                {Array.from({ length: 16 }, (_, stepIdx) => {
                  const on = score.notes.some(
                    (n) => n.track === lane && n.tick === stepIdx * 600,
                  );
                  const beatGroupAlt = Math.floor(stepIdx / 4) % 2 === 1;
                  return (
                    <button
                      type="button"
                      key={stepIdx}
                      data-step={stepIdx}
                      className={`stSiliconePad${on ? " isOn" : ""}${beatGroupAlt ? " isAltGroup" : ""}`}
                      style={
                        {
                          "--pad-accent": meta.color,
                          "--pad-tint": meta.tint,
                        } as React.CSSProperties
                      }
                      aria-pressed={on}
                      aria-label={`${lane} bước ${stepIdx + 1}`}
                      onPointerDown={(e) => {
                        e.preventDefault();
                        onSelectTrack(lane);
                        if (e.button === 2) {
                          dragStrokeRef.current = {
                            laneIdx,
                            enable: false,
                            visited: new Set([stepIdx]),
                          };
                          if (on) onSetStep(laneIdx, stepIdx, false);
                          return;
                        }
                        if (e.button === 0) {
                          const nextEnable = !on;
                          dragStrokeRef.current = {
                            laneIdx,
                            enable: nextEnable,
                            visited: new Set([stepIdx]),
                          };
                          if (nextEnable) onAuditionTrack(laneIdx);
                          onSetStep(laneIdx, stepIdx, nextEnable);
                        }
                      }}
                      onPointerEnter={() => {
                        const stroke = dragStrokeRef.current;
                        if (
                          stroke &&
                          stroke.laneIdx === laneIdx &&
                          !stroke.visited.has(stepIdx)
                        ) {
                          stroke.visited.add(stepIdx);
                          if (stroke.enable !== on) {
                            if (stroke.enable) onAuditionTrack(laneIdx);
                            onSetStep(laneIdx, stepIdx, stroke.enable);
                          }
                        }
                      }}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.preventDefault();
                          onSelectTrack(lane);
                          if (!on) onAuditionTrack(laneIdx);
                          onSetStep(laneIdx, stepIdx, !on);
                        }
                      }}
                    >
                      <span className="stPadLedSlit" aria-hidden="true" />
                    </button>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
