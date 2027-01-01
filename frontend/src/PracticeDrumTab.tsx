import { useCallback, useEffect, useRef, useState } from "react";
import { Pause, Play } from "lucide-react";
import { claimPlayback } from "./playbackFocus";
import { kits } from "./drums10";
import { Deck, pads } from "./deck";

const DRUM_KEYS = ["A", "S", "D", "F", "G", "H", "Z", "X", "C", "V", "B", "N"];
const KEY_TO_PAD: Record<string, number> = {
  a: 0,
  s: 1,
  d: 2,
  f: 3,
  g: 4,
  h: 5,
  z: 6,
  x: 7,
  c: 8,
  v: 9,
  b: 10,
  n: 11,
  j: 6,
  k: 7,
  l: 8,
};

const SEQ_ROWS = [
  { name: "Kick", padIndex: 0 },
  { name: "Clap", padIndex: 2 },
  { name: "Hat", padIndex: 3 },
  { name: "Rim", padIndex: 7 },
] as const;

const INITIAL_GRID: boolean[][] = [
  // Kick: 1, 7, 9
  [
    true, false, false, false, false, false, true, false,
    true, false, false, false, false, false, false, false,
  ],
  // Clap: 5, 13 (beats 2 & 4)
  [
    false, false, false, false, true, false, false, false,
    false, false, false, false, true, false, false, false,
  ],
  // Hat: 1, 3, 5, 7, 9, 11, 13, 15
  [
    true, false, true, false, true, false, true, false,
    true, false, true, false, true, false, true, false,
  ],
  // Rim: 4, 15
  [
    false, false, false, true, false, false, false, false,
    false, false, false, false, false, false, true, false,
  ],
];

export type DrumTelemetry = {
  bpm: number;
  kitName: string;
  offsetMs: number | null;
  playing: boolean;
  onTargetHits: number;
};

export function PracticeDrumTab({
  deck,
  pauseAbx,
  onTelemetry,
  togglePlayRef,
}: {
  deck: Deck;
  pauseAbx: () => void;
  onTelemetry: (t: DrumTelemetry) => void;
  togglePlayRef: React.MutableRefObject<(() => void) | null>;
}) {
  const [kitKey, setKitKey] = useState<string>(deck.kit);
  const [bpm, setBpm] = useState(deck.rate || 108);
  const [swing, setSwing] = useState(deck.swing || 0);
  const [grid, setGrid] = useState<boolean[][]>(INITIAL_GRID);
  const [playing, setPlaying] = useState(false);
  const [currentStep, setCurrentStep] = useState(-1);
  const [activePads, setActivePads] = useState<Set<number>>(new Set());
  const [offsetMs, setOffsetMs] = useState<number | null>(null);
  const [onTargetHits, setOnTargetHits] = useState(0);

  const tapRef = useRef(0);
  const timerRef = useRef<number | null>(null);
  const stepTimeRef = useRef<number>(0);
  const stepRef = useRef<number>(-1);
  const gridRef = useRef(grid);
  const bpmRef = useRef(bpm);
  const swingRef = useRef(swing);
  const kitRef = useRef(kitKey);
  gridRef.current = grid;
  bpmRef.current = bpm;
  swingRef.current = swing;
  kitRef.current = kitKey;

  const kitNames = Object.keys(kits);
  const kitName = kitKey || "Pop R&B";

  useEffect(() => {
    onTelemetry({ bpm, kitName, offsetMs, playing, onTargetHits });
  }, [bpm, kitName, offsetMs, playing, onTargetHits, onTelemetry]);

  const flashPad = useCallback((idx: number) => {
    setActivePads((prev) => {
      const next = new Set(prev);
      next.add(idx);
      return next;
    });
    window.setTimeout(() => {
      setActivePads((prev) => {
        if (!prev.has(idx)) return prev;
        const next = new Set(prev);
        next.delete(idx);
        return next;
      });
    }, 150);
  }, []);

  const stopSeq = useCallback(() => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    setPlaying(false);
    setCurrentStep(-1);
    stepRef.current = -1;
  }, []);

  const startSeq = useCallback(() => {
    pauseAbx();
    claimPlayback(deck);
    stopSeq();
    setPlaying(true);

    let step = 0;
    const tick = () => {
      stepRef.current = step;
      stepTimeRef.current = performance.now();
      setCurrentStep(step);

      SEQ_ROWS.forEach((row, rIdx) => {
        if (gridRef.current[rIdx]?.[step]) {
          deck.hit(row.padIndex, undefined, kitRef.current, true);
          flashPad(row.padIndex);
        }
      });

      const baseMs = 60000 / bpmRef.current / 4;
      const swingShift = (swingRef.current / 100) * baseMs * 0.45;
      const delay = step % 2 === 0 ? baseMs + swingShift : Math.max(40, baseMs - swingShift);
      step = (step + 1) % 16;
      timerRef.current = window.setTimeout(tick, delay);
    };
    tick();
  }, [deck, pauseAbx, stopSeq, flashPad]);

  const togglePlay = useCallback(() => {
    if (playing) stopSeq();
    else startSeq();
  }, [playing, startSeq, stopSeq]);

  togglePlayRef.current = togglePlay;

  useEffect(() => stopSeq, [stopSeq]);

  const triggerPad = useCallback(
    (padIdx: number) => {
      pauseAbx();
      claimPlayback(deck);
      deck.hit(padIdx, undefined, kitRef.current, true);
      flashPad(padIdx);

      // Measure timing offset relative to nearest Clap beat (step 4 or step 12) when playing
      if (stepRef.current >= 0 && padIdx === 2) {
        const stepMs = 60000 / bpmRef.current / 4;
        const now = performance.now();
        const elapsed = now - stepTimeRef.current;
        const curStep = stepRef.current;
        const distTo4 = Math.min(
          Math.abs(curStep - 4),
          16 - Math.abs(curStep - 4),
        );
        const distTo12 = Math.min(
          Math.abs(curStep - 12),
          16 - Math.abs(curStep - 12),
        );
        const targetStep = distTo4 <= distTo12 ? 4 : 12;
        let diffSteps = curStep - targetStep;
        if (diffSteps > 8) diffSteps -= 16;
        if (diffSteps < -8) diffSteps += 16;
        const rawOffset = Math.round(diffSteps * stepMs + elapsed);
        const clamped = Math.max(-30, Math.min(30, rawOffset));
        setOffsetMs(clamped);
        if (Math.abs(clamped) <= 10) {
          setOnTargetHits((h) => h + 1);
        }
      }
    },
    [deck, pauseAbx, flashPad],
  );

  const handleTapTempo = useCallback(() => {
    const now = performance.now();
    if (tapRef.current && now - tapRef.current < 1600) {
      const nextBpm = Math.min(
        220,
        Math.max(40, Math.round(60000 / (now - tapRef.current))),
      );
      deck.rate = nextBpm;
      setBpm(nextBpm);
    }
    tapRef.current = now;
  }, [deck]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (document.querySelector("dialog[open]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      const el = e.target as HTMLElement | null;
      if (el && el.matches("input,textarea,select,[contenteditable]")) return;
      if (e.code === "Space") {
        e.preventDefault();
        togglePlay();
        return;
      }
      const lower = e.key.toLowerCase();
      if (lower === "t") {
        e.preventDefault();
        handleTapTempo();
        return;
      }
      if (lower in KEY_TO_PAD) {
        e.preventDefault();
        triggerPad(KEY_TO_PAD[lower]);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [togglePlay, handleTapTempo, triggerPad]);

  const offsetVal = offsetMs ?? 0;
  const offsetPct = 50 + (offsetVal / 30) * 46;
  const offsetState =
    offsetMs === null
      ? "Chuẩn"
      : Math.abs(offsetMs) <= 10
        ? "Chuẩn"
        : offsetMs < 0
          ? "Hơi sớm"
          : "Hơi trễ";
  const offsetTone =
    offsetMs === null || Math.abs(offsetMs) <= 10
      ? "isSafe"
      : Math.abs(offsetMs) <= 20
        ? "isWarn"
        : "isMiss";

  return (
    <div className="calmPracticeTabBody calmTabEnter">
      {/* 1. 16-Step Sequencer & Clap Timing Meter */}
      <section className="calmStageCard calmSeqCard">
        <div className="calmDrumTopBar">
          <div className="calmDrumTitleLeft">
            <h2>Lưới nhịp 16 bước &amp; Cân phách Clap</h2>
            <select
              aria-label="Bộ trống"
              className="calmDrumKitSelect"
              value={kitKey}
              onChange={(e) => {
                const nextKit = e.target.value;
                deck.kit = nextKit;
                setKitKey(nextKit);
              }}
            >
              {kitNames.map((label) => (
                <option key={label} value={label}>
                  {label}
                </option>
              ))}
            </select>
          </div>

          <div className="calmDrumControlsRight">
            <div className="calmBpmStepper">
              <button
                type="button"
                aria-label="Giảm BPM"
                onClick={() => {
                  const next = Math.max(40, bpm - 1);
                  deck.rate = next;
                  setBpm(next);
                }}
              >
                −
              </button>
              <input
                aria-label="Tempo"
                type="number"
                min={40}
                max={220}
                value={bpm}
                onChange={(e) => {
                  const next = Math.min(220, Math.max(40, +e.target.value || 108));
                  deck.rate = next;
                  setBpm(next);
                }}
              />
              <button
                type="button"
                aria-label="Tăng BPM"
                onClick={() => {
                  const next = Math.min(220, bpm + 1);
                  deck.rate = next;
                  setBpm(next);
                }}
              >
                +
              </button>
            </div>

            <label className="calmSwingInline">
              <span className="studioMono">Swing {swing}%</span>
              <input
                type="range"
                className="calmNeutralSlider"
                min={0}
                max={45}
                value={swing}
                style={
                  { "--fill": `${(swing / 45) * 100}%` } as React.CSSProperties
                }
                onChange={(e) => {
                  const next = +e.target.value;
                  deck.swing = next;
                  setSwing(next);
                }}
              />
            </label>

            <button
              type="button"
              className="calmSubtleBtn"
              onClick={handleTapTempo}
            >
              Tap Tempo <kbd>T</kbd>
            </button>

            <button
              type="button"
              className="calmChampagneBtn"
              aria-pressed={playing}
              onClick={togglePlay}
            >
              {playing ? <Pause /> : <Play />}
              <span>{playing ? "Dừng nhịp" : "Phát nhịp"}</span>
              <kbd>Space</kbd>
            </button>
          </div>
        </div>

        {/* 4×16 Tactile Sequencer Grid */}
        <div className="calmSeqGrid" role="grid" aria-label="Lưới 16 bước trống">
          {SEQ_ROWS.map((row, rIdx) => (
            <div key={row.name} className="calmSeqRow" role="row">
              <span className="calmSeqRowLabel">{row.name}</span>
              <div className="calmSeqCells">
                {Array.from({ length: 16 }, (_, stepIdx) => {
                  const active = grid[rIdx][stepIdx];
                  const isHead = currentStep === stepIdx;
                  const beatGroup = Math.floor(stepIdx / 4) % 2 === 1;
                  return (
                    <button
                      type="button"
                      key={stepIdx}
                      aria-label={`${row.name} bước ${stepIdx + 1}`}
                      aria-pressed={active}
                      className={
                        "calmSeqCell" +
                        (active ? " isActive" : "") +
                        (isHead ? " isPlayhead" : "") +
                        (isHead && active ? " isTriggered" : "") +
                        (beatGroup ? " isBeatAlt" : "")
                      }
                      onClick={() =>
                        setGrid((prev) =>
                          prev.map((r, ri) =>
                            ri === rIdx
                              ? r.map((c, ci) => (ci === stepIdx ? !c : c))
                              : r,
                          ),
                        )
                      }
                    />
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        {/* Timing Offset Meter (-30ms .. 0ms .. +30ms) */}
        <div className="calmTimingMeterRow">
          <span className="calmTimingEdge studioMono">Sớm -30ms</span>
          <div className="calmTimingTrack" aria-hidden="true">
            <span className="calmTimingSafeZone" />
            <span
              className={"calmTimingNeedle " + offsetTone}
              style={{ left: `${offsetPct}%` }}
            />
          </div>
          <span className="calmTimingEdge studioMono">Trễ +30ms</span>
          <div className={"calmTimingReadout " + offsetTone}>
            <strong className="studioMono">
              {offsetVal > 0 ? `+${offsetVal}` : offsetVal} ms
            </strong>
            <small>{offsetState}</small>
          </div>
        </div>
      </section>

      {/* 2. 12-Pad Drum Matrix (2×6 Large MPC-style Pads) */}
      <section className="drums calmStageCard calmPadMatrixCard">
        <div className="calmPadHead">
          <h2>Hộp trống 12-Pad · Drum Matrix</h2>
          <span className="calmPadHint">
            Gõ phím D (Clap) theo nhịp để đo độ lệch ms
          </span>
        </div>

        <div className="pads calmPadGrid">
          {pads.map((padName, idx) => {
            const isHit = activePads.has(idx);
            return (
              <button
                type="button"
                key={padName}
                aria-keyshortcuts={DRUM_KEYS[idx]}
                className={"calmDrumPad" + (isHit ? " isHit" : "")}
                onClick={() => triggerPad(idx)}
              >
                <div className="calmPadTopRow" aria-hidden="true">
                  <span className="calmPadVel studioMono">100</span>
                  <kbd>{DRUM_KEYS[idx]}</kbd>
                </div>
                <strong className="calmPadName">{padName}</strong>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
}
