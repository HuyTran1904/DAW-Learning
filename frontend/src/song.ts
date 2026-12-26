import { wave24 } from "./pcm10";
import { renderBuses, type Playback } from "./audio";
import type { Project, Note } from "./models";
export const lanes = ["Kick", "Clap", "HiHat", "Bass"] as const;
export function song(project: Project): Playback {
  const solo = project.mixer.some((m) => m.solo);
  const pattern = project.patterns[project.active].score;
  const clips =
    project.mode === "PAT"
      ? [{ pattern: project.active, bar: 0, length: 9600 }]
      : project.clips;
  const notes: Note[] = [];
  for (const clip of clips) {
    for (const n of project.patterns[clip.pattern].score.notes) {
      const m = project.mixer[lanes.findIndex((l) => l === n.track)];
      if (
        !m ||
        n.tick >= clip.length ||
        m.mute ||
        !m.volume ||
        (solo && !m.solo)
      )
        continue;
      notes.push({
        ...n,
        tick: n.tick + clip.bar * 9600,
        length: Math.min(n.length, clip.length - n.tick),
        velocity: Math.max(1, Math.round((n.velocity * m.volume) / 100)),
      });
    }
  }
  return { ...pattern, fullTails:true, beats: project.mode === "PAT" ? 4 : 16, notes };
}

export function wav(project: Project, rate: 44100 | 48000 = 48000,track?:Note["track"]) {
  const {pcm,stems}=renderBuses(song(project),rate);
  const data=track?stems.get(track):pcm;
  if(!data)throw new Error("Bè không có tín hiệu");
  return new Blob([wave24([data], rate)], {
    type: "audio/wav",
  });
}
export function saveBlob(blob: Blob, name: string) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
