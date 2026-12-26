import type { Score, Library, Draft, Result } from "./models";
export type * from "./models";
export function move(score: Score, index: number, tick: number): Score {
  return {
    ...score,
    notes: score.notes.map((n, i) =>
      i === index
        ? {
            ...n,
            tick: Math.max(
              0,
              Math.min(Math.round(tick), score.ppq * score.beats - n.length),
            ),
          }
        : n,
    ),
  };
}
export interface Store {
  load(): Promise<Library>;
  save(d: Draft): Promise<Draft>;
  submit(id: string, d: Draft): Promise<Result>;
}
