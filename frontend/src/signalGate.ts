// Count advancing source time only. A jump, background tab or stall starts a fresh interval.
export class SignalGate {
  private elapsed = 0;
  private previous?: number;
  constructor(readonly span: number) {}
  get required() {
    return Math.min(0.24, this.span * 0.55);
  }
  sample(position: number, active: boolean, signal: boolean) {
    const delta = position - (this.previous ?? position);
    this.previous = active ? position : undefined;
    if (!active || !signal || delta <= 0 || delta > 0.12) {
      this.elapsed = 0;
      return false;
    }
    this.elapsed += delta;
    return this.span >= 0.25 && this.elapsed + 1e-8 >= this.required;
  }
}
export function hasSignal(
  samples: Float32Array[],
  rate: number,
  from: number,
  to: number,
) {
  for (const pcm of samples) {
    const end = Math.min(pcm.length, Math.floor(to * rate));
    for (let i = Math.max(0, Math.floor(from * rate)); i < end; i++)
      if (Math.abs(pcm[i]) > 1e-5) return true;
  }
  return false;
}
