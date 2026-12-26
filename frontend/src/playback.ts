export const MIN_PLAY_MS = 500;
export const sources = ["A", "B", "X"] as const;
// Use only audio-clock seconds. The loop position and playback speed are not clocks.
export class PlaybackMeter {
  private totals = [0, 0, 0];
  private cursor = 0;
  private until = Infinity;
  private index = -1;
  constructor(private report: (i: number) => void) {}
  start(
    index: number,
    now: number,
    remaining: number,
    speed: number,
    loop: boolean,
  ) {
    this.index = index;
    this.cursor = now;
    this.until = loop ? Infinity : now + remaining / speed;
  }
  sample(now: number, audible: boolean) {
    const i = this.index;
    if (i < 0 || i >= sources.length) return;
    const elapsed = Math.max(0, Math.min(now, this.until) - this.cursor);
    this.cursor = now;
    if (!audible || this.totals[i] >= MIN_PLAY_MS) return;
    this.totals[i] += elapsed * 1000;
    if (this.totals[i] + 1e-7 >= MIN_PLAY_MS) {
      this.totals[i] = MIN_PLAY_MS;
      this.report(i);
    }
  }
  stop(now: number, audible: boolean) {
    this.sample(now, audible);
    this.index = -1;
  }
}
