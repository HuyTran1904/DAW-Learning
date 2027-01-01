import { useEffect, useMemo, useRef, useState } from "react";
import { Trash2 } from "lucide-react";
import type { Note, Score } from "./models";
import type { StudioMeterSnapshot } from "./studioTypes";

interface StudioPianoRollDockProps {
  score: Score;
  mode: "PAT" | "SONG";
  busy: boolean;
  meterRef: React.MutableRefObject<StudioMeterSnapshot>;
  onSave: (next: Score) => void;
  onAuditionPitch: (midiPitch: number, velocity?: number) => void;
}

const NOTE_NAMES = [
  "C",
  "C#",
  "D",
  "D#",
  "E",
  "F",
  "F#",
  "G",
  "G#",
  "A",
  "A#",
  "B",
];
const BLACK_SEMIS = new Set([1, 3, 6, 8, 10]);
const C_MINOR_SCALE = new Set([0, 2, 3, 5, 7, 8, 10]);

function midiName(pitch: number): string {
  return NOTE_NAMES[pitch % 12] + (Math.floor(pitch / 12) - 1);
}

export function StudioPianoRollDock({
  score,
  mode,
  busy,
  meterRef,
  onSave,
  onAuditionPitch,
}: StudioPianoRollDockProps) {
  const bassNotes = useMemo(
    () =>
      score.notes
        .map((n, idx) => ({ note: n, idx }))
        .filter(({ note }) => note.track === "Bass"),
    [score.notes],
  );

  const [selectedNoteIdx, setSelectedNoteIdx] = useState<number>(
    () => bassNotes[0]?.idx ?? 0,
  );
  const [rangeMode, setRangeMode] = useState<"bass" | "keys">("bass");
  const [lengthInput, setLengthInput] = useState<string>(() =>
    String(score.notes[selectedNoteIdx]?.length ?? 2400),
  );
  const [activeKeyPitch, setActiveKeyPitch] = useState<number | null>(null);

  const glissandoRef = useRef(false);
  const lastGlissPitchRef = useRef<number | null>(null);
  const velDraggingRef = useRef(false);
  const velLaneRef = useRef<HTMLDivElement>(null);
  const playheadRef = useRef<HTMLDivElement>(null);

  const selectedNote = score.notes[selectedNoteIdx] ?? bassNotes[0]?.note;

  useEffect(() => {
    if (selectedNote) {
      setLengthInput(String(selectedNote.length));
    }
  }, [selectedNote?.length, selectedNoteIdx]);

  useEffect(() => {
    const endPointers = () => {
      glissandoRef.current = false;
      lastGlissPitchRef.current = null;
      velDraggingRef.current = false;
      setActiveKeyPitch(null);
    };
    window.addEventListener("pointerup", endPointers);
    return () => window.removeEventListener("pointerup", endPointers);
  }, []);

  // 60fps synced Playhead on Piano Roll Grid
  useEffect(() => {
    let raf = 0;
    const tick = () => {
      const m = meterRef.current;
      if (playheadRef.current) {
        const pct = ((m.position * (mode === "SONG" ? 4 : 1)) % 1) * 100;
        playheadRef.current.style.left = `${Math.max(0, Math.min(100, pct))}%`;
        playheadRef.current.style.opacity =
          m.playing || m.position > 0 ? "1" : "0.4";
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [meterRef, mode]);

  // Pitch rows (high -> low): Bass 808 (F#1=30..G2=43 so A1=33 sits cleanly visible) or Keys (C3=48..C5=72)
  const pitchRows = useMemo(() => {
    const high = rangeMode === "bass" ? 43 : 72;
    const low = rangeMode === "bass" ? 30 : 48;
    const rows: number[] = [];
    for (let p = high; p >= low; p--) rows.push(p);
    return rows;
  }, [rangeMode]);

  function commitNotes(nextNotes: Note[]) {
    if (busy) return;
    onSave({ ...score, notes: nextNotes });
  }

  function handleCellLeftClick(pitch: number, stepIdx: number) {
    const tick = stepIdx * 600;
    const existingIdx = score.notes.findIndex(
      (n) => n.track === "Bass" && n.pitch === pitch && n.tick === tick,
    );
    if (existingIdx >= 0) {
      const next = score.notes.filter((_, i) => i !== existingIdx);
      commitNotes(next);
      return;
    }
    const created: Note = {
      track: "Bass",
      pitch,
      tick,
      length: Math.min(2400, 9600 - tick),
      velocity: 96,
    };
    onAuditionPitch(pitch, created.velocity);
    const next = [...score.notes, created];
    setSelectedNoteIdx(next.length - 1);
    commitNotes(next);
  }

  function handleDeleteNote(noteIdx: number) {
    const next = score.notes.filter((_, i) => i !== noteIdx);
    commitNotes(next);
  }

  function commitLength(raw: string) {
    if (!selectedNote) return;
    const parsed = Math.max(
      300,
      Math.min(9600 - selectedNote.tick, Math.round(Number(raw) || 0)),
    );
    if (!parsed || parsed === selectedNote.length) return;
    const next = score.notes.map((n, i) =>
      i === selectedNoteIdx ? { ...n, length: parsed } : n,
    );
    commitNotes(next);
  }

  function paintVelocityAtEvent(clientX: number, clientY: number) {
    const lane = velLaneRef.current;
    if (!lane || !bassNotes.length) return;
    const rect = lane.getBoundingClientRect();
    const stepRatio = Math.max(
      0,
      Math.min(0.999, (clientX - rect.left) / (rect.width || 1)),
    );
    const stepIdx = Math.floor(stepRatio * 16);
    const velRatio = Math.max(
      0.08,
      Math.min(1, 1 - (clientY - rect.top) / (rect.height || 1)),
    );
    const nextVel = Math.max(12, Math.min(127, Math.round(velRatio * 127)));

    const matchIdx = score.notes.findIndex(
      (n) =>
        n.track === "Bass" && Math.floor(n.tick / 600) === stepIdx,
    );
    if (matchIdx < 0 || score.notes[matchIdx].velocity === nextVel) return;
    const next = score.notes.map((n, i) =>
      i === matchIdx ? { ...n, velocity: nextVel } : n,
    );
    commitNotes(next);
  }

  return (
    <div className="stPianoRollDock stProRollWrap">
      {/* Compact Single-Row Piano Roll Strip */}
      <div className="stProRollToolbar">
        <div className="stProRollLeft">
          <span className="stProRollBadge studioMono">BASS 808 · MIDI</span>
          <div className="stRangeToggle" role="group" aria-label="Quãng đàn">
            <button
              type="button"
              className={rangeMode === "bass" ? "isActive" : ""}
              onClick={() => setRangeMode("bass")}
            >
              Bass A1–C3
            </button>
            <button
              type="button"
              className={rangeMode === "keys" ? "isActive" : ""}
              onClick={() => setRangeMode("keys")}
            >
              Phím C3–C5
            </button>
          </div>

          <label className="stRollField">
            <span>Chọn nốt</span>
            <select
              aria-label="Chọn nốt"
              value={selectedNoteIdx}
              onChange={(e) => setSelectedNoteIdx(Number(e.target.value))}
            >
              {score.notes.map((n, idx) => (
                <option key={idx} value={idx}>
                  {`${n.track} · ${midiName(n.pitch)} · tick ${n.tick}`}
                </option>
              ))}
            </select>
          </label>

          <label className="stRollField">
            <span>Độ dài</span>
            <input
              aria-label="Độ dài"
              type="number"
              min={300}
              max={9600}
              step={300}
              value={lengthInput}
              onChange={(e) => setLengthInput(e.target.value)}
              onBlur={() => commitLength(lengthInput)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  commitLength(lengthInput);
                }
              }}
            />
          </label>
        </div>

        <div className="stProRollRight">
          <span className="stProRollHint">
            Kéo dọc phím để glissando · Click phải xóa nốt · Kéo ngang vẽ Velocity
          </span>
          <button
            type="button"
            className="stPlMiniBtn"
            disabled={busy || bassNotes.length === 0}
            title="Xóa toàn bộ nốt Bass 808 (hỗ trợ Ctrl+Z)"
            onClick={() =>
              commitNotes(score.notes.filter((n) => n.track !== "Bass"))
            }
          >
            <Trash2 />
            <span>Xóa nốt</span>
          </button>
        </div>
      </div>

      {/* Main Keyboard + 16-Step Note Grid */}
      <div className="stProRollGridArea">
        <div
          className="stProRollScroll"
          onContextMenu={(e) => e.preventDefault()}
        >
          <div className="stProRollPlayheadTrack" aria-hidden="true">
            <div ref={playheadRef} className="stProRollPlayheadLine" />
          </div>

          {pitchRows.map((pitch) => {
            const isBlack = BLACK_SEMIS.has(pitch % 12);
            const inScale = C_MINOR_SCALE.has(pitch % 12);
            const label = midiName(pitch);
            const rowNotes = bassNotes.filter(
              ({ note }) => note.pitch === pitch,
            );
            const isKeyActive = activeKeyPitch === pitch;

            return (
              <div
                key={pitch}
                className={`stProRollRow${isBlack ? " isBlackRow" : ""}${inScale ? " isScaleRow" : ""}`}
              >
                {/* Interactive Piano Key (Click + Glissando Drag) */}
                <button
                  type="button"
                  className={`stProPianoKey${isBlack ? " isBlack" : " isWhite"}${isKeyActive ? " isPressed" : ""}`}
                  aria-label={`Phím ${label}`}
                  onPointerDown={(e) => {
                    e.preventDefault();
                    glissandoRef.current = true;
                    lastGlissPitchRef.current = pitch;
                    setActiveKeyPitch(pitch);
                    onAuditionPitch(pitch, 100);
                  }}
                  onPointerEnter={() => {
                    if (
                      glissandoRef.current &&
                      lastGlissPitchRef.current !== pitch
                    ) {
                      lastGlissPitchRef.current = pitch;
                      setActiveKeyPitch(pitch);
                      onAuditionPitch(pitch, 92);
                    }
                  }}
                >
                  <span className="studioMono">{label}</span>
                </button>

                {/* 16-Step Grid Row */}
                <div className="stProRollCells">
                  {Array.from({ length: 16 }, (_, stepIdx) => (
                    <div
                      key={stepIdx}
                      className={`stProRollCell${stepIdx % 4 === 0 ? " isBeatLine" : ""}`}
                      onClick={() => handleCellLeftClick(pitch, stepIdx)}
                    />
                  ))}

                  {rowNotes.map(({ note, idx }) => {
                    const leftPct = (note.tick / 9600) * 100;
                    const widthPct = Math.max(
                      5.5,
                      Math.min(100 - leftPct, (note.length / 9600) * 100),
                    );
                    const isSel = idx === selectedNoteIdx;
                    return (
                      <div
                        key={idx}
                        className={`stProMidiNote${isSel ? " isSelected" : ""}`}
                        style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                        title={`${label} · tick ${note.tick} · dài ${note.length} · vel ${note.velocity} (Click phải xóa)`}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedNoteIdx(idx);
                          onAuditionPitch(note.pitch, note.velocity);
                        }}
                        onContextMenu={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          handleDeleteNote(idx);
                        }}
                      >
                        <span className="studioMono">{label}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Bottom Interactive Lollipop Velocity Lane */}
      <div className="stProVelRow">
        <div className="stProVelLabel studioMono">
          <span>VELOCITY</span>
          <small>{selectedNote ? `${Math.round((selectedNote.velocity / 127) * 100)}%` : "—"}</small>
        </div>
        <div
          ref={velLaneRef}
          className="stProVelLane"
          data-testid="studio-velocity-lane"
          title="Click hoặc kéo ngang để vẽ Velocity (0–100%)"
          onPointerDown={(e) => {
            e.preventDefault();
            velDraggingRef.current = true;
            paintVelocityAtEvent(e.clientX, e.clientY);
          }}
          onPointerMove={(e) => {
            if (velDraggingRef.current) {
              paintVelocityAtEvent(e.clientX, e.clientY);
            }
          }}
        >
          {Array.from({ length: 16 }, (_, stepIdx) => {
            const match = bassNotes.find(
              ({ note }) => Math.floor(note.tick / 600) === stepIdx,
            );
            const pct = match
              ? Math.max(8, Math.min(100, (match.note.velocity / 127) * 100))
              : 0;
            return (
              <div
                key={stepIdx}
                className={`stProVelSlot${stepIdx % 4 === 0 ? " isBeatLine" : ""}`}
              >
                {match && (
                  <div
                    className={`stVelLollipop${match.idx === selectedNoteIdx ? " isSelected" : ""}`}
                    style={{ height: `${pct}%` }}
                  >
                    <i className="stVelHead" />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
