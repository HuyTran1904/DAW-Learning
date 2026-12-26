/** A beat from a local mono float lesson, expressed on the full clip clock. */
export function beatWindow(seconds: number, bpm: number, length: number): [number, number] {
  const step = 60 / bpm;
  const count = Math.ceil(length / step);
  const i = Math.max(0, Math.min(count - 1, Math.floor(seconds / step)));
  return [i * step, Math.min((i + 1) * step, length)];
}

/** Only for Coach's generated WAVE_FORMAT_IEEE_FLOAT examples, never uploads.
 * Native media looping of a short WAV avoids timer drift on busy tabs. */
export function beatWav(raw: Uint8Array, [start, end]: [number, number]): string {
  const src = new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
  let rate = 0;
  let fact = 0;
  if (src.getUint32(0) !== 0x52494646 || src.getUint32(8) !== 0x57415645)
    throw Error("Invalid RIFF preview");
  for (let p = 12; p + 8 <= raw.length;) {
    const size = src.getUint32(p + 4, true);
    const data = p + 8;
    if (data + size > raw.length) break;
    const tag = src.getUint32(p);
    if (tag === 0x666d7420 && size >= 16 && src.getUint16(data, true) === 3 &&
        src.getUint16(data + 2, true) === 1 && src.getUint16(data + 14, true) === 32)
      rate = src.getUint32(data + 4, true);
    if (tag === 0x66616374 && size >= 4) fact = data;
    if (tag === 0x64617461 && rate) {
      const first = Math.round(start * rate);
      const last = Math.round(end * rate);
      const frames = last - first;
      if (!(first >= 0 && frames > 1 && last * 4 <= size)) break;
      const clip = new Uint8Array(data + frames * 4);
      clip.set(raw.subarray(0, data));
      clip.set(raw.subarray(data + first * 4, data + last * 4), data);
      const view = new DataView(clip.buffer);
      view.setUint32(4, clip.length - 8, true);
      view.setUint32(p + 4, frames * 4, true);
      if (fact) view.setUint32(fact, frames, true);
      // Taper 2 ms at both edges. Sustained notes may cross the cut.
      const edge = Math.min(Math.floor(frames / 2), Math.round(.002 * rate));
      for (let i = 0; i < edge; i++) {
        for (const offset of [data + i * 4, clip.length - 4 - i * 4])
          view.setFloat32(offset, view.getFloat32(offset, true) * i / edge, true);
      }
      let binary = "";
      for (let i = 0; i < clip.length; i += 8192)
        binary += String.fromCharCode(...clip.subarray(i, i + 8192));
      return btoa(binary);
    }
    p = data + size + (size % 2);
  }
  throw Error("Invalid beat in Coach preview");
}

/** Native media can report the exact end immediately before wrapping.
 * Keep the absolute position inside the beat even on a 1 ms slider. */
export function playbackPosition(time: number, range: [number, number] | null): number {
  if (!range) return time;
  const [start, end] = range;
  return Math.min(end - .001, start + time % (end - start));
}
