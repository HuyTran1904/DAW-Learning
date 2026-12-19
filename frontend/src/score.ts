export type Note = {
  pitch: number;
  tick: number;
  length: number;
  velocity: number;
  track: string;
};
export type Score = {
  notes: Note[];
  bpm: number;
  ppq: number;
  beats: number;
  unit: number;
};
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
export type Lesson = {
  id: string;
  title: string;
  prerequisites: string[];
  objective: string;
};
export type Draft = { score: Score; revision: number; step: number };
export type Result = { message: string; passed: boolean; score: Score; revision: number; saved?: string };
export type Library = {
  target: Score;
  draft: Draft;
  lessons: Lesson[];
  results: Result[];
};
export interface Store {
  load(): Promise<Library>;
  save(d: Draft): Promise<Draft>;
  submit(id: string, d: Draft): Promise<Result>;
}
