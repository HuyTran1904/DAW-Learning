import { PlaybackMeter } from "./playback";
export type Band = { hz: number; db: number; q: number };
export const initial: Band = { hz: 2500, db: -6, q: 1 };
export const pads = [
  "Kick",
  "Snare",
  "Clap",
  "Hat kín",
  "Hat mở",
  "Perc",
  "Sub",
  "Rim",
  "Snap",
  "Shaker",
  "Tom",
  "Bell",
];
export const keys = "asdfghjklzxc";
export class Deck {
  private output?: AudioContext;
  private decoder = new OfflineAudioContext(1, 1, 22050);
  private get ctx() {
    if (!this.output) {
      const { frequency, gain, Q } = this.filter;
      const volume = this.out.gain.value;
      this.output = new AudioContext({ sampleRate: this.decoder.sampleRate });
      this.out = this.output.createGain();
      this.out.gain.value = volume;
      this.out.connect(this.output.destination);
      this.filter = this.output.createBiquadFilter();
      this.filter.type = "peaking";
      this.filter.connect(this.out);
      this.band({ hz: frequency.value, db: gain.value, q: Q.value });
    }
    return this.output;
  }
  out = this.decoder.createGain();
  filter = this.decoder.createBiquadFilter();
  source?: AudioBufferSourceNode;
  clips: AudioBuffer[] = [];
  private hits = new Map<
    AudioBufferSourceNode,
    { index: number; when: number }
  >();
  beat?: number;
  speed = 1;
  rate = 100;
  swing = 0;
  left = 0;
  right = 4;
  offset = 0;
  started = 0;
  loop = true;
  selected = 0;
  private resumeTimer?: number;
  private meter: PlaybackMeter;
  constructor(report: (index: number) => void = () => {}) {
    this.meter = new PlaybackMeter(report);
    this.filter.type = "peaking";
    this.filter.connect(this.out);

    this.out.gain.value = 0.64;
  }
  async load(id: string) {
    this.clips = await Promise.all(
      ["A", "B", "X"].map(async (name) => {
        const r = await fetch("/api/v1/daily/" + id + "/" + name);
        if (!r.ok) throw Error();
        return this.decoder.decodeAudioData(await r.arrayBuffer());
      }),
    );
  }
  get nyquist() {
    return this.decoder.sampleRate / 2;
  }
  band(b: Band) {
    this.filter.frequency.value = b.hz;
    this.filter.gain.value = b.db;
    this.filter.Q.value = b.q;
    const f = Float32Array.from(
      { length: 161 },
      (_, i) => 20 * Math.pow(this.nyquist / 20, i / 160),
    );
    const mag = new Float32Array(f.length);
    this.filter.getFrequencyResponse(f, mag, new Float32Array(f.length));
    return Array.from(mag, (x) => 20 * Math.log10(x));
  }
  position() {
    if (!this.source) return this.offset;
    const t = this.offset + (this.ctx.currentTime - this.started) * this.speed;
    return this.loop
      ? this.left + ((t - this.left) % (this.right - this.left))
      : Math.min(this.right, t);
  }
  measure() {
    if (this.source)
      this.meter.sample(
        this.ctx.currentTime,
        this.out.gain.value > 0 && this.ctx.state === "running",
      );
  }
  volume(value: number) {
    this.measure();
    this.out.gain.value = value;
  }
  stop() {
    window.clearTimeout(this.resumeTimer);
    this.offset = this.position();
    if (this.source) {
      this.meter.stop(
        this.ctx.currentTime,
        this.out.gain.value > 0 && this.ctx.state === "running",
      );
      this.source.onended = null;
      this.source.stop();
      this.source.disconnect();
      this.source = undefined;
    }
  }
  setLoop(enabled: boolean) {
    // Capture the wrapped position while the old loop bounds still apply.
    this.stop();
    this.loop = enabled;
    return this.offset;
  }
  play(i: number, end: () => void, blocked: () => void) {
    this.stop();
    this.silence();
    if (this.offset >= this.right || this.offset < this.left)
      this.offset = this.left;
    const resume = this.ctx.resume();
    const s = (this.source = this.ctx.createBufferSource());
    this.selected = i;
    s.buffer = this.clips[i === 3 ? 0 : i];
    s.playbackRate.value = this.speed;
    s.loop = this.loop;
    s.loopStart = this.left;
    s.loopEnd = this.right;
    s.connect(i === 3 ? this.filter : this.out);
    this.started = this.ctx.currentTime;
    const failed = () => {
      if (this.source === s) {
        this.stop();
        blocked();
      }
    };
    void resume.catch(failed);
    s.onended = () => {
      if (this.source !== s) return;
      this.stop();
      // A finished selection stays at its right marker. Only a new play rewinds.
      this.offset = this.right;
      end();
    };
    if (this.loop) s.start(0, this.offset);
    else s.start(0, this.offset, this.right - this.offset);
    this.meter.start(
      i,
      this.started,
      this.right - this.offset,
      this.speed,
      this.loop,
    );
    if (this.ctx.state !== "running")
      this.resumeTimer = window.setTimeout(() => {
        if (this.output?.state !== "running") failed();
      }, 1200);
  }
  hit(i: number, when = this.ctx.currentTime) {
    void this.ctx.resume();
    const sr = this.ctx.sampleRate;
    const buf = this.ctx.createBuffer(1, Math.floor(sr * 0.65), sr),
      d = buf.getChannelData(0);
    const freq = [
      55, 190, 850, 7200, 5900, 460, 40, 1040, 1350, 4300, 125, 660,
    ][i];
    const decay = [9, 25, 22, 65, 10, 20, 7, 43, 37, 30, 12, 6][i];
    let seed = 45,
      prev = 0;
    for (let k = 0; k < d.length; k++) {
      const t = k / sr;
      seed = (seed * 16807) % 2147483647;
      const n = seed / 1073741824 - 1;
      const tone = Math.sin(
        2 * Math.PI * freq * t +
          (i === 0 || i === 10 ? 11 * (1 - Math.exp(-70 * t)) : 0),
      );
      const x = [
        tone,
        n + 0.4 * tone,
        n * (0.65 + 0.35 * Math.cos(t * 320)),
        n - prev,
        n - prev,
        tone + 0.25 * n,
        tone,
        tone + 0.5 * Math.sin(15500 * t),
        n + 0.6 * tone,
        n - prev,
        tone,
        tone + 0.4 * Math.sin(t * 10120),
      ][i];
      d[k] = 0.38 * x * Math.exp(-t * decay);
      prev = n;
    }
    const s = this.ctx.createBufferSource();
    s.buffer = buf;
    s.connect(this.out);
    this.hits.set(s, { index: i, when });
    s.onended = () => {
      s.disconnect();
      this.hits.delete(s);
    };
    s.start(when);
  }
  // Do not light scheduled hits before their Web Audio start time.
  padLights() {
    const now = this.output?.currentTime;
    let mask = 0;
    if (now !== undefined && this.output?.state === "running") {
      for (const { index, when } of this.hits.values()) {
        if (now >= when && now - when < 0.16) mask |= 1 << index;
      }
    }
    return { mask, pending: this.hits.size > 0 || this.beat !== undefined };
  }
  sequence() {
    this.silence();
    let next = this.ctx.currentTime + 0.03,
      i = 0;
    const schedule = () => {
      while (next < this.ctx.currentTime + 0.12) {
        const step = 30 / this.rate;
        this.hit(
          [0, 3, 1, 3, 0, 3, 2, 4][i % 8],
          next + ((i % 2) * step * this.swing) / 100,
        );
        next += step;
        i++;
      }
    };
    schedule();
    this.beat = window.setInterval(schedule, 40);
  }
  silence() {
    window.clearInterval(this.beat);
    this.beat = undefined;
    for (const s of this.hits.keys()) {
      s.stop();
      s.disconnect();
    }
    this.hits.clear();
  }
  close() {
    this.stop();
    this.silence();
    void this.output?.close();
  }
}
