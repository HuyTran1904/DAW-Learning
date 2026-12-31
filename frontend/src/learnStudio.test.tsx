// @vitest-environment jsdom
import { createRef } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import { MemoryRouter } from "react-router-dom";
import { cleanup, fireEvent, render } from "@testing-library/react";
import { buildPatchBayGraph, classifySkillDomain } from "./learnDomain";
import { LearnControlBar } from "./LearnControlBar";
import { LearnPatchBay } from "./LearnPatchBay";
import { LearnTierGrid } from "./LearnTierGrid";
import { LearnInspectorDock } from "./LearnInspectorDock";
import type { Lesson } from "./models";

afterEach(cleanup);

const SAMPLE_LESSONS: Lesson[] = [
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
    id: "gain_staging",
    title: "Gain staging",
    level: "Cơ bản",
    minutes: 20,
    objective: "Phân biệt mức thu đầu vào với mức phát lại trên fader.",
    prerequisites: ["signal_flow"],
    steps: 1,
    confirmed: false,
    due: true,
    reason: "",
  },
  {
    id: "level_balance",
    title: "Cân bằng âm lượng",
    level: "Trung cấp",
    minutes: 20,
    objective: "Dùng fader đặt vocal và piano ở hai vai trò.",
    prerequisites: ["gain_staging"],
    steps: 0,
    confirmed: false,
    due: false,
    reason: "",
  },
];

describe("Learn Studio (/learn) Patch Bay, Tier Grid & Inspector", () => {
  test("buildPatchBayGraph lights incoming prerequisite cables Cyan and outgoing unlock cables Champagne", () => {
    const graph = buildPatchBayGraph(
      SAMPLE_LESSONS,
      SAMPLE_LESSONS,
      "gain_staging",
      "all",
    );
    const inEdge = graph.edges.find(
      (e) => e.from === "signal_flow" && e.to === "gain_staging",
    );
    const outEdge = graph.edges.find(
      (e) => e.from === "gain_staging" && e.to === "level_balance",
    );
    expect(inEdge?.flow).toBe("incoming");
    expect(outEdge?.flow).toBe("outgoing");
    expect(classifySkillDomain(SAMPLE_LESSONS[0])).toBe("dsp");
    expect(classifySkillDomain(SAMPLE_LESSONS[2])).toBe("mix");
  });

  test("LearnControlBar toggles segmented view, due filter, and Bổ trợ dropdown", () => {
    const onViewModeChange = vi.fn();
    const onToggleDueOnly = vi.fn();
    const view = render(
      <MemoryRouter>
        <LearnControlBar
          resumeLesson={SAMPLE_LESSONS[1]}
          dueCount={1}
          dueOnly={false}
          onToggleDueOnly={onToggleDueOnly}
          onOpenLesson={vi.fn()}
          query=""
          onQueryChange={vi.fn()}
          searchInputRef={createRef()}
          viewMode="map"
          onViewModeChange={onViewModeChange}
        />
      </MemoryRouter>,
    );

    fireEvent.click(view.getByRole("tab", { name: "Danh sách theo tầng" }));
    expect(onViewModeChange).toHaveBeenCalledWith("list");

    fireEvent.click(view.getByRole("button", { name: /Cần ôn/ }));
    expect(onToggleDueOnly).toHaveBeenCalledTimes(1);

    const supportBtn = view.getByRole("button", { name: /Bổ trợ/ });
    expect(supportBtn.getAttribute("aria-expanded")).toBe("false");
    fireEvent.click(supportBtn);
    expect(supportBtn.getAttribute("aria-expanded")).toBe("true");
  });

  test("LearnPatchBay, LearnTierGrid and LearnInspectorDock preserve .row links in lesson order without truncation", () => {
    const onSelect = vi.fn();
    const patch = render(
      <MemoryRouter>
        <LearnPatchBay
          lessons={SAMPLE_LESSONS}
          allLessons={SAMPLE_LESSONS}
          selectedId="gain_staging"
          onSelect={onSelect}
          onOpenLesson={vi.fn()}
          genre="all"
          onGenreChange={vi.fn()}
          activeGoal=""
          goalSaving={false}
          onGoalChange={vi.fn()}
          isFull={true}
          onToggleFull={vi.fn()}
          goalStatus=""
        />
      </MemoryRouter>,
    );

    const rows = Array.from(patch.container.querySelectorAll("a.row")).map(
      (a) => a.getAttribute("href"),
    );
    expect(rows).toEqual([
      "/learn/signal_flow",
      "/learn/gain_staging",
      "/learn/level_balance",
    ]);
    patch.unmount();

    const grid = render(
      <MemoryRouter>
        <LearnTierGrid
          lessons={SAMPLE_LESSONS}
          allLessons={SAMPLE_LESSONS}
          selectedId="gain_staging"
          onSelect={onSelect}
          onOpenLesson={vi.fn()}
          genre="all"
          onGenreChange={vi.fn()}
          activeGoal=""
          goalSaving={false}
          onGoalChange={vi.fn()}
          isFull={true}
          onToggleFull={vi.fn()}
          goalStatus=""
        />
      </MemoryRouter>,
    );
    expect(grid.getByText("Tất cả tầng")).toBeTruthy();
    grid.unmount();

    const graph = buildPatchBayGraph(
      SAMPLE_LESSONS,
      SAMPLE_LESSONS,
      "gain_staging",
      "all",
    );
    const dock = render(
      <MemoryRouter>
        <LearnInspectorDock
          lesson={SAMPLE_LESSONS[1]}
          allLessons={SAMPLE_LESSONS}
          tierIndex={1}
          code="02"
          dueLessons={[SAMPLE_LESSONS[1]]}
          codeMap={graph.codeMap}
          onSelectSkill={onSelect}
          onOpenLesson={vi.fn()}
          onSelectGenre={vi.fn()}
        />
      </MemoryRouter>,
    );
    fireEvent.click(dock.getByRole("button", { name: /Đường đi tín hiệu/ }));
    expect(onSelect).toHaveBeenCalledWith("signal_flow");
  });
});
