import { describe, expect, it } from "vitest";
import type { Advice } from "./models";
import { practiceGuide, reviewTitle } from "./practiceGuide";

const id = "live-midi-ornament:12.2.6 Ornament";
const check = "So hai đầu nốt.";
const mistake = "Áp dụng nhiều lần.";
const verification = check + " Lỗi dễ gặp · " + mistake;
const task = "Đổi dấu Position.";
const demo: Advice = {
  scope: "knowledge",
  summary: "Flam",
  next_action: "Chọn nốt.",
  demo_seconds: 3,
  mix_prompt: "Nghe cú gõ phụ.",
  practice: task + " " + verification,
  verify: "So B rồi A.",
  sources: [{ id, author: "Ableton", title: "MIDI Tools", section: "12.2.6 Ornament", url: "", note: "" }],
  claims: [{ kind: "verification", scope: "knowledge", text: verification, evidence: [id] }],
};

describe("practice instructions", () => {
  it("keeps the DAW check separate from the demo and the reminder", () => {
    expect(practiceGuide(demo)).toEqual({ task, check, mistake });
    expect(reviewTitle(demo)).toContain("Ornament");
  });

  it("does not detach a partial match, a different source, or unverified prose", () => {
    for (const answer of [
      { ...demo, practice: demo.practice + " Vẫn còn bước khác." },
      { ...demo, claims: [] },
      { ...demo, claims: [{ ...demo.claims![0], evidence: ["other"] }] },
      { ...demo, sources: demo.sources!.concat(demo.sources!) },
      { ...demo, demo_seconds: 0 },
      { ...demo, scope: "missing" },
    ]) {
      expect(practiceGuide(answer)).toBeUndefined();
    }
  });

  it("accepts a check with no pitfall and skips repeated title text", () => {
    const answer = {
      ...demo,
      practice: task + " " + check,
      claims: [{ ...demo.claims![0], text: check }],
      sources: [{ ...demo.sources![0], section: "MIDI Tools" }],
    };
    expect(practiceGuide(answer)).toEqual({ task, check, mistake: undefined });
    expect(reviewTitle(answer)).toBe("MIDI Tools");
  });
});
