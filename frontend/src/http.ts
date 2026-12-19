import type { Store, Draft, Result, Library } from "./score";
export async function request<T>(
  route: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const response = await fetch("/api/v1/" + route, {
    method,
    headers: { "content-type": "application/json", "x-classroom": "1" },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(8000),
  });
  if (!response.ok)
    throw new Error(response.status === 409 ? "conflict" : "offline");
  return response.json();
}
export const http: Store = {
  load: () => request<Library>("home"),
  save: (d) => request<Draft>("draft", "PUT", d),
  submit: (attempt_id, draft) =>
    request<Result>("attempts", "POST", {
      attempt_id,
      draft,
      lesson: "midi_edit",
      exercise: "clap",
      content: 1,
    }),
};
