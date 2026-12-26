import type { Advice } from "./models";

export function reviewTitle(answer?: Advice): string | undefined {
  const source = answer?.sources?.[0];
  if (!source) return;
  const { title, section } = source;
  if (!section || title.includes(section)) return title;
  if (section.includes(title)) return section;
  return title + " · " + section;
}

export type PracticeGuide = { task: string; check: string; mistake?: string };

export function practiceGuide(answer: Advice): PracticeGuide | undefined {
  const { practice, sources, claims } = answer;
  if (answer.scope !== "knowledge" || !answer.demo_seconds || !answer.mix_prompt ||
      sources?.length !== 1 || !practice) return;

  // During an A/B comparison the API moves the original DAW verification
  // into practice. Split only a complete claim linked to this exact chapter.
  const verified = claims?.find((claim) =>
    claim.kind === "verification" && claim.scope === "knowledge" &&
    claim.evidence.length === 1 && claim.evidence[0] === sources[0].id &&
    claim.text && practice.endsWith(" " + claim.text),
  );
  if (!verified) return;
  const task = practice.slice(0, -verified.text.length).trimEnd();
  const [check, ...rest] = verified.text.split(" Lỗi dễ gặp · ");
  if (!task || !check || rest.length > 1 || rest[0] === "") return;
  return { task, check, mistake: rest[0] };
}
