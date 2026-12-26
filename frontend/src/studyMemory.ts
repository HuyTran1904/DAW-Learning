import type { Notebook } from "./models";
export const remember = "self.pc.1";
export function last(): {
  id: string;
  name: string;
  book?: Notebook;
  minutes?: number;
  step?: number;
  product?: string;
} {
  try {
    const item = JSON.parse(localStorage.getItem(remember) || "null");
    if (
      typeof item?.name !== "string" ||
      !/^[ZFPIAR]0[1-8]\.(0[1-9]|10)$/.test(item?.id) ||
      typeof item?.book?.profile !== "string" ||
      typeof item?.book?.project !== "string"
    ) {
      return { id: "", name: "" };
    }
    return item;
  } catch {
    return { id: "", name: "" };
  }
}
