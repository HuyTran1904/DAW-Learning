import { readFileSync } from "node:fs";
import { expect, it } from "vitest";
import { guides } from "./flGuides";
import { kits, padNames } from "./drums10";
import { keyboards, basses } from "./voices10";
import { patches } from "./synth10";
import { trials } from "./trials10";
import { vocalTasks } from "./vocal10";
import { lessonDemos } from "./lessonDemo10";
import type { DeepLesson } from "./models";

it("keeps every guided audition attached to a real listening task and available control", () => {
  const instruments = [
    ...padNames,
    ...Object.keys({ ...keyboards, ...basses, ...patches }),
  ];
  expect(kits.Pop).toBeDefined();
  const prompts = new Set<string>();
  for (const [id, exercise] of Object.entries(lessonDemos)) {
    if (!exercise) throw Error(id);
    const row: DeepLesson = JSON.parse(
      readFileSync("../coach/depth91/" + id + ".json", "utf8"),
    );
    expect(row.id).toBe(id);
    expect(row.media, id).not.toBe("none");
    expect(prompts.has(exercise.check)).toBe(false);
    prompts.add(exercise.check);
    const url = new URL(exercise.href, "http://localhost");
    expect(url.origin).toBe("http://localhost");
    const value = (key: string) => url.searchParams.get(key);
    if (url.pathname === "/studio/fl") {
      if (value("voice"))
        expect(Object.keys(vocalTasks)).toContain(value("voice"));
      else {
        expect(guides.map((g) => g[0])).toContain(value("topic"));
        expect(Object.keys(trials)).toContain(value("trial"));
      }
    } else if (url.pathname === "/studio/sound")
      expect(instruments).toContain(value("instrument"));
    else expect(url.pathname).toBe("/studio/arrange");
  }
  expect(prompts.size).toBeGreaterThan(60);
});
