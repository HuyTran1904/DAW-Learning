// @vitest-environment jsdom
import { describe, expect, test } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { fireEvent, render } from "@testing-library/react";
import { CommandPalette } from "./CommandPalette";
import { SkillConstellation } from "./SkillConstellation";
import { AudioCharts, MeterBridge } from "./AudioInspector";
import type { Analysis, Lesson } from "./models";

const FIXTURE_LESSONS: Lesson[] = [
  {
    id: "signal_flow",
    title: "Đường đi tín hiệu",
    level: "Cơ bản",
    minutes: 15,
    objective: "Lần theo tín hiệu từ đầu vào đến master.",
    prerequisites: [],
    steps: 3,
    confirmed: true,
    due: false,
    reason: "",
  },
  {
    id: "bass_808",
    title: "Chỉnh tông bass 808",
    level: "Trung cấp",
    minutes: 20,
    objective: "Giữ 808 đúng giọng và không đè kick.",
    prerequisites: ["signal_flow"],
    steps: 1,
    confirmed: false,
    due: true,
    reason: "",
  },
];

describe("Hybrid Aurora UI components", () => {
  test("CommandPalette mounts dialog only when opened and filters Vietnamese without diacritics", () => {
    const view = render(
      <MemoryRouter>
        <CommandPalette lessons={FIXTURE_LESSONS} />
      </MemoryRouter>,
    );
    expect(view.container.querySelector("dialog")).toBeNull();
    fireEvent.click(view.getByLabelText("Tìm nhanh Studio"));
    expect(view.container.querySelector("dialog")).not.toBeNull();
    const search = view.getByLabelText("Từ khóa tìm nhanh Studio");
    fireEvent.change(search, { target: { value: "duong di tin hieu" } });
    expect(view.getByText("Đường đi tín hiệu")).toBeTruthy();
    expect(view.getByText("Có minh chứng")).toBeTruthy();
  });

  test("SkillConstellation renders layered SVG nodes and genre filter pills without .row links", () => {
    const view = render(
      <MemoryRouter>
        <SkillConstellation
          lessons={FIXTURE_LESSONS}
          activeGoal="bass_808"
          resumeId="signal_flow"
        />
      </MemoryRouter>,
    );
    expect(view.container.querySelectorAll(".row").length).toBe(0);
    expect(view.container.querySelectorAll(".constellationOrb").length).toBe(2);
    fireEvent.click(view.getByText("Melodic Trap"));
    expect(
      view.getByText("Melodic Trap").getAttribute("aria-pressed"),
    ).toBe("true");
  });

  test("MeterBridge and AudioCharts render deterministic metrics, delta and 5 acoustic bands", () => {
    const sample: Analysis = {
      format: "WAV 48000 Hz stereo",
      start: 0,
      duration: 10,
      total: 120,
      title: "Mẫu kiểm tra",
      evidence: "Peak trong ngưỡng an toàn",
      limitation: "Chỉ đại diện đoạn 10 giây",
      action: "Nghe lại ở cùng mức",
      loudness: "-14.0",
      metrics: [
        { name: "Sample peak (dBFS)", value: -1.25 },
        { name: "Integrated loudness (LUFS)", value: -14.2 },
      ],
      envelope: [0.1, 0.45, 0.8, 0.3],
      frequencies: [20, 100, 440, 2000, 10000, 20000],
      db: [-60, -28, -12, -24, -42, -78],
    };
    const view = render(
      <>
        <MeterBridge
          values={sample.metrics}
          before={[{ name: "Sample peak (dBFS)", value: -2.25 }]}
        />
        <AudioCharts data={sample} playProgress={0.5} />
      </>,
    );
    expect(view.getByText(/Δ 1.000/)).toBeTruthy();
    expect(view.getByLabelText("Phổ Welch")).toBeTruthy();
    expect(view.getByText("Mid / Vocal")).toBeTruthy();

    const compact = render(<MeterBridge values={sample.metrics} compactLabels />);
    expect(compact.getByText("SAMPLE PEAK")).toBeTruthy();
    expect(compact.getByText("-1.3 dBFS")).toBeTruthy();
    expect(compact.getByText("INTEGRATED")).toBeTruthy();
    expect(compact.getByText("-14.2 LUFS")).toBeTruthy();
  });
});
