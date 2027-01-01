import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Play } from "lucide-react";

type Inversion = 0 | 1 | 2;

const PROGRESSION = [
  {
    roman: "I",
    name: "Cmaj7",
    formula: "1-3-5-7",
    hint: "Hợp âm 7 trưởng gồm Bậc 1 (R) – 3 trưởng (+4) – 5 đúng (+7) – 7 trưởng (+11).",
    notes: [48, 52, 55, 59], // C3 E3 G3 B3
  },
  {
    roman: "vi",
    name: "Am7",
    formula: "1-b3-5-b7",
    hint: "Hợp âm 7 thứ gồm Bậc 1 (R) – 3 thứ (+3) – 5 đúng (+7) – 7 thứ (+10).",
    notes: [57, 60, 64, 67], // A3 C4 E4 G4
  },
  {
    roman: "IV",
    name: "Fmaj7",
    formula: "1-3-5-7",
    hint: "Hợp âm Fmaj7 tạo độ mở mềm mại: F3 – A3 – C4 – E4.",
    notes: [53, 57, 60, 64], // F3 A3 C4 E4
  },
  {
    roman: "V",
    name: "G9",
    formula: "1-3-5-b7-9",
    hint: "Hợp âm Dominant G9 dẫn về chủ âm Cmaj7: G3 – B3 – D4 – F4.",
    notes: [55, 59, 62, 65], // G3 B3 D4 F4
  },
] as const;

const NOTE_NAMES = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"];
const WHITE_KEYS = [
  48, 50, 52, 53, 55, 57, 59, 60, 62, 64, 65, 67, 69, 71,
];
const BLACK_KEYS = [
  { midi: 49, slot: 0.72 },
  { midi: 51, slot: 1.72 },
  { midi: 54, slot: 3.72 },
  { midi: 56, slot: 4.72 },
  { midi: 58, slot: 5.72 },
  { midi: 61, slot: 7.72 },
  { midi: 63, slot: 8.72 },
  { midi: 66, slot: 10.72 },
  { midi: 68, slot: 11.72 },
  { midi: 70, slot: 12.72 },
];

function midiName(m: number) {
  return NOTE_NAMES[m % 12] + (Math.floor(m / 12) - 1);
}

function midiHz(m: number) {
  return 440 * Math.pow(2, (m - 69) / 12);
}

function invertNotes(base: readonly number[], inv: Inversion): number[] {
  const arr = [...base];
  for (let i = 0; i < inv; i++) {
    const first = arr.shift();
    if (first !== undefined) arr.push(first + 12 <= 71 ? first + 12 : first);
  }
  return arr.sort((a, b) => a - b);
}

export type ChordTelemetry = {
  chordName: string;
  formula: string;
  inversionLabel: string;
  matched: boolean;
  passedCount: number;
};

export function PracticeChordTab({
  onTelemetry,
  playSampleRef,
}: {
  onTelemetry: (t: ChordTelemetry) => void;
  playSampleRef: React.MutableRefObject<(() => void) | null>;
}) {
  const [subMode, setSubMode] = useState<"build" | "ear">("build");
  const [chordIdx, setChordIdx] = useState(0);
  const [inversion, setInversion] = useState<Inversion>(0);
  const [held, setHeld] = useState<number[]>([48, 52, 55, 59]);
  const [checkMsg, setCheckMsg] = useState<string>("");
  const [passedCount, setPassedCount] = useState(0);
  const [loopingProg, setLoopingProg] = useState(false);

  const ctxRef = useRef<AudioContext | null>(null);
  const loopTimerRef = useRef<number | null>(null);

  const targetChord = PROGRESSION[chordIdx];
  const targetNotes = useMemo(
    () => invertNotes(targetChord.notes, inversion),
    [targetChord, inversion],
  );
  const inversionLabel = ["Thế gốc", "Đảo 1", "Đảo 2"][inversion];

  const isExactMatch = useMemo(() => {
    if (held.length !== targetNotes.length) return false;
    const sorted = [...held].sort((a, b) => a - b);
    return sorted.every((v, i) => v === targetNotes[i]);
  }, [held, targetNotes]);

  useEffect(() => {
    onTelemetry({
      chordName: targetChord.name,
      formula: targetChord.formula,
      inversionLabel,
      matched: isExactMatch,
      passedCount,
    });
  }, [targetChord, inversionLabel, isExactMatch, passedCount, onTelemetry]);

  const ensureCtx = useCallback(() => {
    if (typeof AudioContext === "undefined") return null;
    if (!ctxRef.current || ctxRef.current.state === "closed") {
      ctxRef.current = new AudioContext();
    }
    if (ctxRef.current.state === "suspended") {
      void ctxRef.current.resume();
    }
    return ctxRef.current;
  }, []);

  const stopProg = useCallback(() => {
    if (loopTimerRef.current !== null) {
      window.clearTimeout(loopTimerRef.current);
      loopTimerRef.current = null;
    }
    setLoopingProg(false);
  }, []);

  useEffect(
    () => () => {
      stopProg();
      if (ctxRef.current) {
        void ctxRef.current.close().catch(() => {});
        ctxRef.current = null;
      }
    },
    [stopProg],
  );

  const playChord = useCallback(
    (notes: readonly number[], duration = 1.15) => {
      const ctx = ensureCtx();
      if (!ctx || !notes.length) return;
      const now = ctx.currentTime + 0.02;
      const master = ctx.createGain();
      master.gain.setValueAtTime(0.24 / Math.sqrt(notes.length), now);
      master.connect(ctx.destination);

      notes.forEach((m, idx) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = idx === 0 ? "triangle" : "sine";
        osc.frequency.setValueAtTime(midiHz(m), now + idx * 0.02);
        gain.gain.setValueAtTime(0.0001, now + idx * 0.02);
        gain.gain.linearRampToValueAtTime(0.9, now + idx * 0.02 + 0.03);
        gain.gain.exponentialRampToValueAtTime(
          0.001,
          now + idx * 0.02 + duration,
        );
        osc.connect(gain);
        gain.connect(master);
        osc.start(now + idx * 0.02);
        osc.stop(now + idx * 0.02 + duration + 0.05);
      });
    },
    [ensureCtx],
  );

  const playTarget = useCallback(() => {
    playChord(targetNotes, 1.1);
  }, [playChord, targetNotes]);

  playSampleRef.current = playTarget;

  const toggleKey = (midi: number) => {
    setCheckMsg("");
    playChord([midi], 0.55);
    setHeld((prev) =>
      prev.includes(midi)
        ? prev.filter((x) => x !== midi)
        : [...prev, midi].sort((a, b) => a - b),
    );
  };

  const handleCheck = useCallback(() => {
    playChord(held.length ? held : targetNotes, 0.9);
    if (isExactMatch) {
      setCheckMsg(`Chính xác · ${targetChord.name} (${inversionLabel}) khớp chuẩn!`);
      setPassedCount((c) => c + 1);
    } else {
      setCheckMsg(
        `Chưa khớp · Cần đủ ${targetNotes.map(midiName).join(" · ")} cho ${targetChord.name}.`,
      );
    }
  }, [held, targetNotes, isExactMatch, targetChord.name, inversionLabel, playChord]);

  const toggleProgressionLoop = () => {
    if (loopingProg) {
      stopProg();
      return;
    }
    setLoopingProg(true);
    let step = 0;
    const run = () => {
      const ch = PROGRESSION[step];
      setChordIdx(step);
      setInversion(0);
      setHeld([...ch.notes]);
      setCheckMsg("");
      playChord(ch.notes, 1.2);
      step = (step + 1) % PROGRESSION.length;
      loopTimerRef.current = window.setTimeout(run, 1350);
    };
    run();
  };

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (document.querySelector("dialog[open]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      const el = e.target as HTMLElement | null;
      if (el && el.matches("input,textarea,select,[contenteditable]")) return;
      if (e.code === "Space") {
        e.preventDefault();
        playTarget();
      } else if (e.key === "Enter") {
        e.preventDefault();
        handleCheck();
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [playTarget, handleCheck]);

  const rootPitchClass = targetChord.notes[0] % 12;
  const intervalLabel = (midi: number) => {
    const diff = (((midi % 12) - rootPitchClass) + 12) % 12;
    const map: Record<number, string> = {
      0: "R",
      2: "9",
      3: "b3",
      4: "3",
      5: "4",
      7: "5",
      10: "b7",
      11: "7",
    };
    return map[diff] || `+${diff}`;
  };

  return (
    <div className="calmPracticeTabBody calmTabEnter">
      <section className="calmStageCard calmChordMainCard">
        <div className="calmChordTopStrip">
          <div className="calmChordTopLeft">
            <div className="calmMiniSeg">
              <button
                type="button"
                aria-pressed={subMode === "build"}
                onClick={() => setSubMode("build")}
              >
                Dựng hợp âm
              </button>
              <button
                type="button"
                aria-pressed={subMode === "ear"}
                onClick={() => setSubMode("ear")}
              >
                Nghe nhận diện
              </button>
            </div>
            <strong className="calmChordPrompt">
              Dựng hợp âm {targetChord.name} · {inversionLabel}
            </strong>
            <div className="calmMiniSeg" role="group" aria-label="Đảo thể hợp âm">
              {([0, 1, 2] as const).map((inv) => (
                <button
                  type="button"
                  key={inv}
                  aria-pressed={inversion === inv}
                  onClick={() => {
                    setInversion(inv);
                    const nextNotes = invertNotes(targetChord.notes, inv);
                    setHeld(nextNotes);
                    setCheckMsg("");
                    playChord(nextNotes, 0.9);
                  }}
                >
                  {["Thế gốc", "Đảo 1", "Đảo 2"][inv]}
                </button>
              ))}
            </div>
          </div>

          <div className="calmChordTopRight">
            <button
              type="button"
              className="calmSubtleBtn"
              onClick={playTarget}
            >
              <Play />
              <span>Nghe mẫu</span>
              <kbd>Space</kbd>
            </button>
            <button
              type="button"
              className="calmSubtleBtn"
              onClick={() => {
                setHeld([]);
                setCheckMsg("");
              }}
            >
              Xóa phím
            </button>
            <button
              type="button"
              className="calmChampagneBtn"
              onClick={handleCheck}
            >
              <span>Kiểm tra</span>
              <kbd>Enter</kbd>
            </button>
          </div>
        </div>

        {/* Held Notes & Chord Structure Bar */}
        <div className="calmChordStructureRow">
          <div className="calmHeldNotesGroup">
            <span className="calmStructureLabel studioMono">NỐT ĐANG GIỮ:</span>
            {held.length ? (
              held.map((m) => (
                <span key={m} className="calmHeldNotePill studioMono">
                  {midiName(m)} <em>({intervalLabel(m)})</em>
                </span>
              ))
            ) : (
              <span className="calmStructureEmpty">Chưa giữ phím nào</span>
            )}
          </div>
          <span
            className={
              "calmChordMatchBadge" + (isExactMatch ? " isMatch" : "")
            }
          >
            {checkMsg ||
              (isExactMatch
                ? `${targetChord.name} (Khớp chuẩn)`
                : `${held.length}/${targetNotes.length} nốt`)}
          </span>
        </div>

        {/* 2-Octave Studio Piano Keyboard (C3 - B4) */}
        <div className="calmTwoOctaveBoard" role="group" aria-label="Bàn phím 2 quãng tám C3 đến B4">
          <div className="calmTwoOctaveWhites">
            {WHITE_KEYS.map((m) => {
              const active = held.includes(m);
              const isC = m % 12 === 0;
              return (
                <button
                  type="button"
                  key={m}
                  aria-pressed={active}
                  className={
                    "calmStudioWhiteKey" +
                    (active ? " isHeld" : "") +
                    (isC ? " isOctaveC" : "")
                  }
                  onClick={() => toggleKey(m)}
                >
                  <span className="studioMono">
                    {isC ? midiName(m) : NOTE_NAMES[m % 12]}
                  </span>
                </button>
              );
            })}
          </div>
          {BLACK_KEYS.map((bk) => {
            const active = held.includes(bk.midi);
            return (
              <button
                type="button"
                key={bk.midi}
                aria-label={midiName(bk.midi)}
                aria-pressed={active}
                style={{ left: `${(bk.slot / WHITE_KEYS.length) * 100}%` }}
                className={"calmStudioBlackKey" + (active ? " isHeld" : "")}
                onClick={() => toggleKey(bk.midi)}
              />
            );
          })}
        </div>

        <p className="calmChordFormulaHint">Gợi ý: {targetChord.hint}</p>
      </section>

      {/* 4-Bar Chord Progression Audition Strip */}
      <section className="calmStageCard calmProgCard">
        <div className="calmProgHead">
          <strong>Vòng hợp âm mẫu · Pop R&amp;B (C Major)</strong>
          <button
            type="button"
            className={"calmSubtleBtn" + (loopingProg ? " isActive" : "")}
            onClick={toggleProgressionLoop}
          >
            <Play />
            <span>{loopingProg ? "Dừng vòng hợp âm" : "Nghe vòng hợp âm"}</span>
          </button>
        </div>

        <div className="calmProgGrid">
          {PROGRESSION.map((ch, idx) => {
            const isActive = idx === chordIdx;
            return (
              <button
                type="button"
                key={ch.name}
                className={"calmProgTile" + (isActive ? " isActive" : "")}
                onClick={() => {
                  stopProg();
                  setChordIdx(idx);
                  setInversion(0);
                  setHeld([...ch.notes]);
                  setCheckMsg("");
                  playChord(ch.notes, 1.0);
                }}
              >
                <span className="calmProgRoman studioMono">{ch.roman}</span>
                <strong>{ch.name}</strong>
                <span className="calmProgPlayGlyph" aria-hidden="true">
                  ▸
                </span>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
}
