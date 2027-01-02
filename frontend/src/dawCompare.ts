import type { MidiRegion, ReturnedNote } from "./models";
import { render, type Playback } from "./audio";
import type { AudioPair } from "./productionAudio";

export function timeAt(m: MidiRegion, beat: number) {
  let t = 0;
  for (let i = 0; i < m.tempo.length; i++) {
    const x = m.tempo[i],
      start = x.tick / m.ppq;
    if (start >= beat) break;
    t +=
      ((Math.min(beat, (m.tempo[i + 1]?.tick ?? Infinity) / m.ppq) - start) *
        x.micros) /
      1e6;
  }
  return t;
}
const key = (n: ReturnedNote) =>
  [n.lane, n.channel, ...(n.channel === 10 ? [n.pitch] : [])].join("/");
export function groups(m: MidiRegion) {
  const map = new Map<string, ReturnedNote[]>();
  for (const n of m.notes) {
    const k = key(n);
    if (!map.has(k)) map.set(k, []);
    map.get(k)!.push(n);
  }
  return map;
}
export function match(a: MidiRegion, b: MidiRegion) {
  const result: Record<string, string> = {};
  const right = [...groups(b)];
  for (const [k, [n]] of groups(a)) {
    const same = right.filter(
      ([, [r]]) =>
        r.channel === n.channel && (n.channel !== 10 || r.pitch === n.pitch),
    );
    const label = right.filter(
      ([, [r]]) =>
        r.name &&
        n.name.toLowerCase() === r.name.toLowerCase() &&
        (n.channel !== 10 || r.pitch === n.pitch),
    );
    if (label.length === 1) result[k] = label[0][0];
    else if (same.length === 1) result[k] = same[0][0];
  }
  const ids = Object.values(result);
  for (const k in result)
    if (ids.indexOf(result[k]) !== ids.lastIndexOf(result[k])) delete result[k];
  return result;
}
type Diff = {
  layer: string;
  beat: number;
  to: number;
  text: string;
  maybe: boolean;
};
const sorted = (notes: ReturnedNote[], q: number) =>
  notes
    .map((n) => ({
      beat: n.tick / q,
      len: n.length / q,
      pitch: n.pitch,
      v: n.velocity,
    }))
    .sort(
      (x, y) =>
        x.beat - y.beat || x.pitch - y.pitch || x.len - y.len || x.v - y.v,
    );
const num = (n: number) => +n.toFixed(6);
export function compare(
  a: MidiRegion,
  b: MidiRegion,
  map: Record<string, string>,
  tiny = false,
) {
  const left = groups(a),
    right = groups(b),
    eps = tiny ? 1e-9 : 1 / 480;
  const changes: Diff[] = [];
  const pairs = [...left]
    .filter(([k]) => right.has(map[k]))
    .map(([k, notes]) => ({
      layer: notes[0].name,
      x: sorted(notes, a.ppq),
      y: sorted(right.get(map[k])!, b.ppq),
    }));
  let shift = 0;
  if (
    pairs.length === left.size &&
    a.notes.length > 1 &&
    a.notes.length === b.notes.length
  ) {
    const d = pairs[0].y[0].beat - pairs[0].x[0].beat;
    if (
      Math.abs(d) > eps &&
      pairs.every(
        ({ x, y }) =>
          x.length === y.length &&
          x.every(
            (n, i) =>
              n.pitch === y[i].pitch && Math.abs(y[i].beat - n.beat - d) < 1e-9,
          ),
      )
    ) {
      shift = d;
      changes.push({
        layer: "Cả vùng",
        beat: 0,
        to: Math.max(0, d),
        text: "Dịch " + num(d) + " phách · kiểm điểm đầu",
        maybe: true,
      });
    }
  }
  for (const { layer, x, y } of pairs) {
    const used = new Set<number>(),
      picked = new Map<number, number>();
    // Reserve identical events before matching edited notes, including repeated strikes.
    for (const pass of [0, 1, 2]) {
      x.forEach((n, i) => {
        if (picked.has(i)) return;
        let best = Infinity,
          index = -1;
        y.forEach((r, j) => {
          if (used.has(j)) return;
          const distance = Math.abs(r.beat - shift - n.beat);
          const pitch = Math.abs(n.pitch - r.pitch);
          if (distance > 1 || (pitch && distance > eps)) return;
          if (
            pass === 0 &&
            (distance > 1e-9 ||
              pitch ||
              n.v !== r.v ||
              Math.abs(n.len - r.len) > 1e-9)
          )
            return;
          if (pass === 1 && (distance > eps || pitch)) return;
          const cost =
            distance +
            pitch * 0.08 +
            Math.min(0.01, Math.abs(r.len - n.len) * 0.01) +
            Math.abs(r.v - n.v) * 0.00001;
          if (cost < best) {
            best = cost;
            index = j;
          }
        });
        if (index >= 0) {
          picked.set(i, index);
          used.add(index);
        }
      });
    }
    x.forEach((n, i) => {
      const r = y[picked.get(i) ?? -1],
        beat = n.beat,
        to = r?.beat ?? beat + shift;
      const add = (text: string) =>
        changes.push({
          layer,
          beat,
          to,
          text,
          maybe:
            a.overlapping ||
            b.overlapping ||
            !r ||
            Math.abs(beat + shift - to) > 0.5,
        });
      if (!r) {
        add("Xóa nốt " + n.pitch);
        return;
      }
      const update = (name: string, before: number, after: number) =>
        add(name + " " + num(before) + " → " + num(after));
      if (Math.abs(to - shift - beat) > eps) update("Vị trí", beat, to);
      if (n.pitch !== r.pitch) update("Cao độ", n.pitch, r.pitch);
      if (Math.abs(n.len - r.len) > eps) update("Trường độ", n.len, r.len);
      if (n.v !== r.v) update("Velocity", n.v, r.v);
    });
    y.forEach((n, i) => {
      if (!used.has(i))
        changes.push({
          layer,
          to: n.beat,
          beat: n.beat - shift,
          text: "Thêm nốt " + n.pitch,
          maybe: true,
        });
    });
  }
  return changes.sort((x, y) => x.beat - y.beat);
}
export function listenMidi(
  m: MidiRegion,
  solo = "",
  colors: Record<string, string> = {},
): AudioPair {
  const rate = 24000,
    beats = timeAt(m, m.end / m.ppq);
  const voice = (n: ReturnedNote): Playback["notes"][number]["track"] => {
    const label = colors[key(n)] ?? n.name;
    if (n.channel === 10 && [36, 39, 42].includes(n.pitch))
      return n.pitch === 36 ? "Kick" : n.pitch === 39 ? "Clap" : "HiHat";
    return label === "Bass" ? "Bass" : "Piano";
  };
  const notes = m.notes
    .filter((n) => !solo || key(n) === solo)
    .map((n) => {
      const tick = timeAt(m, n.tick / m.ppq) * 480;
      return {
        track: voice(n),
        tick,
        length: timeAt(m, (n.tick + n.length) / m.ppq) * 480 - tick,
        pitch: n.pitch,
        velocity: n.velocity,
      };
    });
  if (
    beats > 240 ||
    beats < 0.001 ||
    notes.reduce((s, n) => s + n.length, 0) > 480 * 1800
  )
    throw Error("Đoạn quá dài hoặc quá ngắn để nghe. Trích lại ít ô hơn.");
  return {
    channels: [render({ ppq: 480, beats, bpm: 60, unit: 4, notes }, rate)],
    rate,
  };
}
export function segment(a: AudioPair, start: number, len: number) {
  const i = Math.round(start * a.rate);
  if (i < 0 || i >= a.channels[0].length)
    throw Error("Ngoài thời lượng. Căn lại mốc trước khi nghe.");
  return {
    rate: a.rate,
    channels: a.channels.map((c) =>
      c.subarray(i, i + Math.max(1, Math.round(a.rate * len))),
    ),
  };
}
