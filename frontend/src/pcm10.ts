/** Local buffer primitives. The measurement path never calls preview DSP. */
export class PcmCache {
  private readonly items = new Map<string, Float32Array>();
  private size = 0;
  constructor(private readonly capacity = 8 * 1024 * 1024) {}
  get bytes() {
    return this.size;
  }
  sample(key: string, make: () => Float32Array) {
    const cached = this.items.get(key);
    if (cached) {
      this.items.delete(key);
      this.items.set(key, cached);
      return cached;
    }
    const value = make();
    if (value.byteLength > this.capacity) return value;
    while (this.size + value.byteLength > this.capacity) {
      const first = this.items.keys().next().value!;
      this.size -= this.items.get(first)!.byteLength;
      this.items.delete(first);
    }
    this.items.set(key, value);
    this.size += value.byteLength;
    return value;
  }
  clear() {
    this.items.clear();
    this.size = 0;
  }
}

export function inspectPcm(pcm: Float32Array) {
  if (!pcm.length) throw new RangeError("Không có mẫu âm thanh.");
  let peak = 0,
    sum = 0,
    power = 0;
  for (const x of pcm) {
    if (!Number.isFinite(x)) throw new RangeError("Mẫu không hợp lệ.");
    peak = Math.max(peak, Math.abs(x));
    sum += x;
    power += x * x;
  }
  return { peak, dc: sum / pcm.length, rms: Math.sqrt(power / pcm.length) };
}

/** Only synthesized music bus overloads are attenuated. No dynamics processing. */
export function headroom<T extends Float32Array>(pcm: T, ceiling = 0.92) {
  const { peak } = inspectPcm(pcm);
  if (peak > ceiling) {
    const gain = ceiling / peak;
    for (let i = 0; i < pcm.length; i++) pcm[i] *= gain;
  }
  return pcm;
}

export function wave24(channels: Float32Array[], rate: number) {
  return pcmWave(channels,rate,24)
}
export function pcmWave(channels: Float32Array[], rate: number, bits:16|24) {
  if (![44100, 48000].includes(rate)) throw new RangeError("Định dạng WAV");
  return sourcePcmWave(channels, rate, bits);
}

// Audio excerpts keep the decoded sample clock. Delivery presets stay restricted above.
export function sourcePcmWave(channels: Float32Array[], rate: number, bits:16|24) {
  const size=bits/8
  if (!Number.isInteger(rate) || rate < 8000 || rate > 384000 || ![1, 2].includes(channels.length))
    throw new RangeError("Định dạng WAV");
  const frames = channels[0].length;
  for (const c of channels) {
    if (c.length !== frames || inspectPcm(c).peak > 1)
      throw new RangeError("Kiểm tra số mẫu và mức đỉnh.");
  }
  const bytes = frames * channels.length * size;
  const data = new DataView(new ArrayBuffer(44 + bytes + (bytes % 2)));
  function tag(at: number, name: string) {
    for (let i = 0; i < 4; i++) data.setUint8(at + i, name.charCodeAt(i));
  }
  tag(0, "RIFF");
  data.setUint32(4, data.byteLength - 8, true);
  tag(8, "WAVE");
  tag(12, "fmt ");
  data.setUint32(16, 16, true);
  data.setUint16(20, 1, true);
  data.setUint16(22, channels.length, true);
  data.setUint32(24, rate, true);
  data.setUint32(28, rate * channels.length * size, true);
  data.setUint16(32, channels.length * size, true);
  data.setUint16(34, bits, true);
  tag(36, "data");
  data.setUint32(40, bytes, true);
  let offset = 44;
  for (let i = 0; i < frames; i++)
    for (const channel of channels) {
      if(bits===16){
        data.setInt16(offset, Math.min(32767,Math.round(channel[i]*32768)),true)
        offset+=2
        continue
      }
      const value = Math.min(8388607, Math.round(channel[i] * 8388608));
      data.setUint8(offset++, value);
      data.setUint8(offset++, value >> 8);
      data.setUint8(offset++, value >> 16);
    }
  return data.buffer;
}
