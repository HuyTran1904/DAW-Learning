import type { RecordEntry } from "./models";

export const reviewAt=(saved:number,week:boolean)=>saved+(week?168:48)*3600000;
export function reviewDates(records: RecordEntry[]) {
  const first = records.find(
    (r) => r.entry.state === "checked" && r.entry.brief === 1,
  );
  if (!first) return [];
  return (["recall", "week"] as const).map((challenge, index) => {
    const at = reviewAt(Date.parse(first.saved),!!index);
    // Re-saving old notes after the boundary is not a fresh attempt.
    const seen = new Set<number>();
    const done = records.some((r) => {
      if (
        r.entry.unit !== first.entry.unit ||
        r.entry.state !== "checked" ||
        seen.has(r.entry.brief)
      )
        return false;
      seen.add(r.entry.brief);
      return (
        r.entry.independent &&
        (r.entry.version === 1 ? !index : r.entry.challenge === challenge) &&
        Date.parse(r.saved) >= at
      );
    });
    return { challenge, at, done, label: index ? "7 ngày" : "48 giờ" };
  });
}

export const localDate = (at: number) =>
  new Date(at).toLocaleString("vi", { timeZone: "Asia/Ho_Chi_Minh" });
export const localDay = (at: number) =>
  new Date(at + 7 * 3600000).toISOString().slice(0, 10);
export function searchText(q: string) {
  return q
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replaceAll("đ", "d")
    .trim();
}
export const symptoms: Record<string, string> = {
  "P03.09": "bass ù trầm phình",
  "I05.08": "bass ù",
  "Z01.08": "không nghe tiếng mất tiếng im ru",
  "P06.04": "chorus không mở",
  "I04.09": "giọng bị chìm giọng bị che",
  "I05.07": "giọng bị chìm lời không rõ",
  "A01.10": "đổi hòa âm tái hòa âm dưới bè chính",
};
