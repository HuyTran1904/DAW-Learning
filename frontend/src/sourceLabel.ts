import type { Source } from "./models";

export function sourceLabel({
  author,
  title,
  section,
}: Pick<Source, "author" | "title" | "section">): string {
  const locator = section.startsWith(title + " · ")
    ? section.slice(title.length + 3)
    : section;
  const includeLocator =
    locator && locator !== title && !title.endsWith(" " + locator);
  return [author, title, includeLocator ? locator : ""]
    .filter(Boolean)
    .join(" · ");
}
