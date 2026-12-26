import type { StudyCard } from "./models";

export async function loadStudyCards(signal: AbortSignal): Promise<StudyCard[]> {
  const response = await fetch("/api/v1/study-cards?include_terms=true&include_daw=true&include_listening=true", {
    signal,
  });
  if (!response.ok) throw Error();
  const data: StudyCard[] = await response.json();
  if (!Array.isArray(data) || !data.every((c) =>
    c && /^ref-[a-z0-9-]+$/.test(c.topic) &&
    [c.objective, c.publisher, c.group, c.section, c.prompt].every(
      (v) => typeof v === "string" && v.length > 0,
    ))) throw Error();
  return data;
}
