import { expect, it } from "vitest";
import { sourceLabel } from "./sourceLabel";

it.each([
  [
    "Piano roll Snap to scale",
    "Piano roll Snap to scale · Snap incoming MIDI",
    "Piano roll Snap to scale · Snap incoming MIDI",
  ],
  [
    "Piano roll Chord Stamp",
    "Piano roll Chord Stamp · Chord Stamp",
    "Piano roll Chord Stamp",
  ],
  ["Mixer", "Mixer", "Mixer"],
  ["Mixer", "Mixer tracks", "Mixer · Mixer tracks"],
  ["Piano roll", "Scale · Note names", "Piano roll · Scale · Note names"],
  ["Delay", "PreDelay", "Delay · PreDelay"],
])("keeps the distinct locator for %s / %s", (title, section, expected) => {
  expect(sourceLabel({ author: "Image-Line", title, section })).toBe(
    "Image-Line · " + expected,
  );
});
