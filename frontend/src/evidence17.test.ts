import { it, expect } from "vitest";
import { missingDelivery } from "./singer16";
it("U04 reject out of brief and equal seconds", () => {
  for (const [changed, control] of [
    ["9:59", "0:04"],
    ["0:60", "0:03"],
    ["0:05", "00:05"],
  ])
    expect(missingDelivery({ changed, control }).join(" ")).toContain(
      "hai mốc",
    );
});

import { seconds, valid, inRange, reconcile, freshDraft } from "./evidence17";
import { idea, answers, withFields } from "./work16";
import type { WaveProof } from "./models";
const waves: WaveProof[] = (["A", "B", "C"] as const).map((slot) => ({
  slot,
  digest: slot.repeat(64),
  seconds: 65,
  rate: 44100,
  peak: 0.2,
}));
it("U04 half open endpoints and distinct offsets", () => {
  expect(["1:04", "1:05", "9:59", "0:60"].map((s) => valid(s, 65))).toEqual([
    true,
    false,
    false,
    false,
  ]);
  expect(valid("9:59", 600)).toBe(true);
  expect(seconds("0:05")).toBe(seconds("00:05"));
  expect(
    inRange(
      { changed: "0:05", control: "0:12", offsetControl: "00:05" },
      waves,
      true,
      "brief",
    ),
  ).toBe(false);
});
it("U02 U03 distinguish C, AB, text and history", () => {
  const source = withFields(
    { ...idea(), waves },
    {
      refAB: "1",
      refC: "3",
      take: "Giữ B",
      level: "ok",
      region: "0:02",
      wins: "A",
      cost: "B",
      after: "Quay lại B",
      versionC: "mix",
      changed: "0:05",
      control: "0:10",
      why: "dày",
      side: "khô",
      resultC: "rõ",
      changeC: "đuôi",
      r1_target: "1",
    },
  );
  const notes = withFields(source, { region: "00:02", why: "dày hơn" });
  expect(answers(reconcile(source, notes, "brief")).refC).toBe("3");
  function replace(slot: string) {
    return answers(
      reconcile(
        source,
        {
          ...source,
          waves: waves.map((w) =>
            w.slot === slot ? { ...w, digest: "d".repeat(64) } : w,
          ),
        },
        "brief",
      ),
    );
  }
  expect(replace("C")).toMatchObject({ refAB: "1", r1_target: "1" });
  expect(replace("C").refC).toBeUndefined();
  expect(replace("B").refAB).toBeUndefined();
  expect(replace("B").refC).toBeUndefined();
  expect(answers(freshDraft(source)).r1_target).toBeUndefined();
  expect(answers(source).refC).toBe("3");
});

import { repeats } from "./practice17";
it("delivery self-check stays with the specific C audio and region", () => {
  const old = withFields(
    { ...idea(), waves },
    {
      refAB: "1",
      refC: "2",
      refPack: "2",
      take: "Giữ B",
      level: "ok",
      region: "0:02",
      wins: "A",
      cost: "B",
      after: "Giữ bản C",
      versionC: "mix",
      changed: "0:05",
      control: "0:10",
      why: "dày",
      side: "khô",
      resultC: "rõ",
      changeC: "đuôi",
      vocalTest: "Mở được",
      instrumentalTest: "Mở được",
    },
  );
  const newer = reconcile(old, withFields(old, { lengthC: "6" }), "brief");
  expect(answers(newer).refAB).toBe("1");
  expect(answers(newer).refPack).toBeUndefined();
  const rebound = withFields(newer, { refC: "3" });
  expect(missingDelivery(answers(rebound), waves).join(" ")).toContain(
    "tự kiểm lại",
  );
  expect(
    answers(reconcile(old, withFields(old, { why: "Sửa chữ" }), "brief"))
      .refPack,
  ).toBe("2");
});
it("review dates come from the first independent output, not every edit", () => {
  const data = withFields(
    { ...idea(), pads: [0, 1, 0, 0] },
    { blindNote: "Ô 4 · phách 4 · 1 = B" },
  );
  const versions = ["2026-01-01T00:00:00Z", "2026-01-02T00:00:00Z"].map(
    (saved, i) => ({ saved, revision: i + 1, data }),
  );
  expect(
    repeats({
      key: { kind: "beat", profile: "qa", project: "new" },
      existing: true,
      versions,
    }).map((x) => new Date(x.at).getUTCDate()),
  ).toEqual([3, 8]);
});

it("V03 V08 replacement of C invalidates comparison only, B invalidates handoff", () => {
  const base = withFields(
    { ...idea(), waves },
    {
      refAB: "1",
      refC: "2",
      take: "Giữ B",
      region: "0:02",
      wins: "rõ",
      cost: "khô",
      level: "đã cân",
      after: "Quay lại B",
      versionC: "mix",
      changed: "0:25",
      control: "0:42",
      why: "giữ rộng",
      side: "khô",
      resultC: "rõ",
      changeC: "vang",
      finalSlot: "B",
      finalRevision: "1",
      finalDigest: waves[1].digest,
      refPack: "3",
      coachId: "attempt",
      coachPair: "C",
      coachRef: "3",
      coachResult: "Có đánh đổi",
      coachReason: "khô",
      coachDecision: "Bỏ",
      r1_target: "1",
    },
  );
  function changeSlot(slot: string) {
    return answers(
      reconcile(
        base,
        {
          ...base,
          waves: waves.map((w) =>
            w.slot === slot ? { ...w, digest: "d".repeat(64) } : w,
          ),
        },
        "brief",
      ),
    );
  }
  const trial = changeSlot("C");
  expect(trial.refAB).toBe("1");
  expect(trial.refPack).toBe("3");
  expect(trial.refC).toBeUndefined();
  expect(trial.coachRef).toBeUndefined();
  expect(trial.coachResult).toBeUndefined();
  expect(trial.coachCheck).toBe("yes");
  const replaced = changeSlot("B");
  expect(replaced.refPack).toBeUndefined();
  expect(replaced.finalSlot).toBeUndefined();
  expect(replaced.r1_target).toBe("1");
  expect(
    answers(reconcile(base, withFields(base, { why: "Sửa chính tả" }), "brief"))
      .coachRef,
  ).toBe("3");
});
