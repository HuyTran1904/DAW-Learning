import type { PieceData, PieceBar } from "./models";
import type { Playback } from "./audio";

export const emptyBar = (): PieceBar => ({
  kick: 0,
  clap: 0,
  bass: [0, 0, 0, 0],
  harmony: 0,
  melody: [0, 0, 0, 0],
});
export const emptyPiece = (): PieceData => ({
  bars: Array.from({ length: 16 }, emptyBar),
  tonic: 0,
  minor: false,
  bpm: 100,
  cursor: 0,
  support: "blank",
  rationale: "",
  repair: "",
  change_bar: 1,
  compared: false,
  fl: false,
  checked: false,
  wave: null,
  matches: false,
});
export function tone(d: PieceData, degree: number) {
  const scale = d.minor ? [0, 2, 3, 5, 7, 8, 10] : [0, 2, 4, 5, 7, 9, 11];
  return (
    60 + d.tonic + scale[(degree - 1) % 7] + 12 * Math.floor((degree - 1) / 7)
  );
}
export type Part =
  "all" | "kick" | "bass" | "pair" | "melody" | "chords" | "bottom";
export function arrangePiece(
  d: PieceData,
  start = 0,
  size = 16,
  part: Part = "all",
): Playback {
  const notes: Playback["notes"] = [];
  for (const [i, b] of d.bars.slice(start, start + size).entries()) {
    const at = i * 1920;
    const clipStart=notes.length;
    for (const n of b.clip?.notes ?? []) {
      if (
        part === "all" ||
        (part === "melody" && b.clip?.layer === "line") ||
        (part === "chords" && b.clip?.layer === "voicing") ||
        (part === "bottom" &&
          b.clip?.layer === "voicing" &&
          !b.clip.notes.some((m) => m.tick === n.tick && m.pitch < n.pitch)) ||
        ((part === "kick" || part === "pair") && n.track === "Kick")
      )
        if(!notes.slice(clipStart).some(c=>c.track===n.track && c.pitch===n.pitch && c.tick===at+n.tick)) notes.push({ ...n, tick: at + n.tick });
    }
    const gridStart=notes.length;
    if (b.harmony && ["all", "chords", "bottom"].includes(part))
      for (const gap of [0, 2, 4]
        .map((n, j) => n + (j < (b.inversion ?? 0) ? 7 : 0))
        .sort((a, b) => a - b)
        .slice(0, part === "bottom" ? 1 : 3))
        notes.push({
          track: "Piano",
          pitch: tone(d, b.harmony + gap) - 12,
          tick: at,
          length: 1800,
          velocity: 44,
        });
    for (let j = 0; j < 4; j++) {
      const tick = at + j * 480;
      if (["all", "kick", "pair"].includes(part) && b.kick & (1 << j))
        notes.push({
          track: "Kick",
          pitch: 36,
          tick,
          length: 200,
          velocity: b.accent === j + 1 ? 110 : 80,
        });
      if (part === "all" && b.clap & (1 << j))
        notes.push({
          track: "Clap",
          pitch: 39,
          tick,
          length: 200,
          velocity: b.accent === j + 1 ? 105 : 76,
        });
      if (b.bass[j] && ["all", "bass", "pair"].includes(part))
        notes.push({
          track: "Bass",
          pitch: tone(d, b.bass[j]) - 24,
          tick,
          length: 360,
          velocity: 56,
        });
      if (b.melody[j] && ["all", "melody"].includes(part))
        notes.push({
          track: "Piano",
          pitch: tone(d, b.melody[j]),
          tick,
          length: 405,
          velocity: 76,
        });
    }
    // One attack for the same layer, pitch and onset. Never merge melody with harmony.
    if (b.clip) {
      const clipNotes=notes.slice(clipStart,gridStart);
      for(let j=notes.length-1;j>=gridStart;j--){
        const n=notes[j];
        const layer=n.track==="Piano"?(n.length===1800?"voicing":"line"):n.track==="Bass"?"bass":"rhythm";
        if(layer===b.clip.layer && clipNotes.some(c=>c.pitch===n.pitch && c.track===n.track && c.tick===n.tick)) notes.splice(j,1)
      }
    }
  }
  return { notes, unit: 4, bpm: d.bpm, beats: size * 4, ppq: 480 };
}
