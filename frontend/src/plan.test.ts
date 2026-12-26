import { it, expect } from "vitest";
import { nextAction } from "./plan";
import type { Library } from "./models";
for (const [
  label,
  revision,
  step,
  passed,
  clap_today,
  eq_today,
  review_due,
  kind,
] of [
  ["new", 0, 0, false, false, 0, false, "clap"],
  ["editing", 1, 2, true, true, 1, false, "clap"],
  ["retry", 2, 4, false, false, 0, false, "clap"],
  ["pass", 3, 4, true, true, 0, false, "listen"],
  ["one", 3, 4, true, true, 1, true, "listen"],
  ["done", 3, 4, true, true, 3, false, "course"],
  ["due", 3, 4, true, true, 3, true, "review"],
  ["resume", 0, 0, false, true, 3, false, "course"],
  ["next day", 3, 4, true, false, 0, false, "clap"],
] as const)
  it(label, () => {
    const plan = nextAction({
      draft: { revision, step },
      results: [{ passed }],
      rewards: { clap_today, eq_today, review_due },
      resume: "tone",
      lessons: [{ id: "tone", steps: 1 }],
      path: [],
      suggested: [],
    } as unknown as Library);
    expect(plan.kind).toBe(kind);
    if (kind === "course") expect(plan.to).toBe("/learn/tone");
  });
