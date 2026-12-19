import { render, type Playback } from "./audio";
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
  return { ...pattern, beats: project.mode === "PAT" ? 4 : 16, notes };
}

export function wav(project: Project) {
  const rate = 24000;
  const pcm = render(song(project), rate);
  const buffer = new ArrayBuffer(44 + pcm.length * 2),
    view = new DataView(buffer);
  function tag(pos: number, s: string) {
    for (let i = 0; i < s.length; i++) view.setUint8(pos + i, s.charCodeAt(i));
  }
  tag(0, "RIFF");
  view.setUint32(4, buffer.byteLength - 8, true);
  tag(8, "WAVEfmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, rate, true);
  view.setUint32(28, rate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  tag(36, "data");
  view.setUint32(40, pcm.length * 2, true);
  pcm.forEach((p, i) =>
    view.setInt16(
      44 + 2 * i,
      Math.round(Math.max(-1, Math.min(1, p)) * 32767),
      true,
    ),
  );
  return new Blob([buffer], { type: "audio/wav" });
}
export function saveBlob(blob: Blob, name: string) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
