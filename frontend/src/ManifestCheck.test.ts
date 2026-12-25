import { expect, it } from "vitest";
import { comparePaths } from "./ManifestCheck";
it("compares actual relative files including nested names and normalized Vietnamese", () => {
  const names = ["Âm/a.wav", "Mix/a.wav"];
  expect(
    comparePaths(
      names.join("\r\n").replaceAll("/", "\\").normalize("NFD"),
      names.map((path) => ({ path, size: 123 })),
    ),
  ).toEqual({ expected: 2, found: 2, problems: [] });
});
it("reports duplicates, absent, unexpected, zero-byte and case-only differences separately", () => {
  const list = "A.wav\na.wav\nB.wav\nC:/d.wav\n../e.wav";
  const report = comparePaths(list, [
    { path: "a.wav", size: 0 },
    { path: "f.wav", size: 5 },
  ]);
  expect(report.problems).toHaveLength(7);
  for (const term of [
    "trùng",
    "Thiếu",
    "Ngoài",
    "rỗng",
    "Khác chữ",
    "C:/",
    "../",
  ])
    expect(report.problems.some((p) => p.includes(term))).toBe(true);
});
it("never marks empty lists or a path without a directory root as checked", () => {
  expect(comparePaths("", []).problems).toHaveLength(2);
  expect(
    comparePaths("a.wav", [{ path: "", size: 42 }]).problems.length,
  ).toBeGreaterThan(0);
});
