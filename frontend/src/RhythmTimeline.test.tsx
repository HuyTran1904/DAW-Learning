// @vitest-environment jsdom
import { expect, test } from "vitest";
import { render } from "@testing-library/react";
import { RhythmTimeline } from "./RhythmTimeline";

test("swing offsets fit one readout while the beat button keeps full details", () => {
  const hits = [0, 237.5, 375, 612.5].map(start_ms => ({
    start_ms, duration_ms: 65, level: .6, hz: null,
  }));
  const view = render(<RhythmTimeline map={{ bpm: 80, hits }} length={3}
    position={0} move={() => {}} />);
  expect(view.getByText("4 tiếng ở 0 / 237,5 / 375 / 612,5 ms · Mỗi tiếng dài 65 ms")).toBeTruthy();
  expect(view.getByRole("button", { name: /Phách 1 · trùng mốc.*sau mốc 612,5 ms, dài 65 ms/ })).toBeTruthy();
  view.unmount();
});
