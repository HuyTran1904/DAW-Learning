import { expect, test } from "vitest";
import { read, blank } from "./CoachMemory";
import { examplePrompt } from "./reviewExample";

test.each([
  ["ref-mt-howtowritejazzchords", "ref-ninth-D9", "D9"],
  ["ref-mt-jazzchordbasics", "ref-ninth-E♭maj9", "E♭maj9"],
  ["ref-mt-jazzchordbasics", "ref-ninth-F♯m9", "F♯m9"],
  ["ref-mt-diatonicchordsinminor", "ref-minor-fs", "Fa thăng thứ"],
  ["ref-unsw-beats", "ref-beats-4400-4405", "440,5 Hz"],
  ["ref-mt-invertedtriads", "ref-bass-cze-czg", "C/E và C/G"],
  ["ref-mt-neighbortones", "ref-line-d-eb-d", "D – E♭ – D"],
  ["ref-mt-passingtones", "ref-line-a-b-c", "A – B – C"],
  ["ref-mt-intervalsintroduction", "ref-pitch-d-c-g", "C xuống G"],
  ["ref-mt-augmentedanddiminishedintervals", "ref-pitch-u-c-fs", "C lên F♯"],
  ["ref-mt-triadsintroduction", "ref-pitch-u-c-eb-g", "C – E♭ – G"],
])("rebuilds a public exercise prompt for %s", (chapter, key, fragment) => {
  expect(examplePrompt(chapter, key)).toContain(fragment);
  expect(examplePrompt("ref-fl-midi", key)).toBeUndefined();
});

test("backups keep only the supported exercise keys on the right chapter", () => {
  const skill = "ref-mt-diatonicchordsinminor";
  const attempts = ["ref-minor-d", "ref-minor-gb", "ref-minor-a-private", "ref-beats-4400-4440",
    null, 12, undefined].map(example => ({ skill, example, date: 1, repeat: true }));
  const restored = read(JSON.stringify({ ...blank, key: "scope", version: 3, attempts }), "scope");
  expect(restored.attempts).toHaveLength(attempts.length);
  expect(restored.attempts.map(a => a.example).filter(Boolean)).toEqual(["ref-minor-d"]);
  expect(examplePrompt("ref-unsw-beats", "ref-beats-4400-6000")).toBeUndefined();
  expect(examplePrompt("ref-unsw-beats", "ref-beats-800-799")).toBeUndefined();
});

test("a saved ninth allows only one canonical chord and no attachment text", () => {
  const skill = "ref-mt-howtowritejazzchords";
  const attempts = ["D9", "F♯m9", "D9.wav", "C9/E", "BbM9", "D9 E9", "G7", "F9\n"]
    .map(symbol => ({ skill, example: "ref-ninth-" + symbol, date: 1, repeat: true }));
  const restored = read(JSON.stringify({ ...blank, key: "scope", version: 3, attempts }), "scope");
  expect(restored.attempts.map(a => a.example).filter(Boolean)).toEqual(["ref-ninth-D9", "ref-ninth-F♯m9"]);
});
