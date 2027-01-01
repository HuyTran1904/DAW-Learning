import { useEffect, useRef, useState } from "react";
import { request } from "./http";
import type { Notebook, PageRow } from "./models";

export function usePages<T extends object>(
  book: Notebook,
  lane: string,
  initial: T,
) {
  const [rows, setRows] = useState<PageRow[]>([]);
  const [data, set] = useState<T>(initial);
  const [loaded, ready] = useState(false);
  const [error, warn] = useState("");
  const [busy, wait] = useState(false);
  const key = JSON.stringify([
    "production",
    book.profile.trim().toLowerCase().normalize(),
    book.project.trim().toLowerCase().normalize(),
    lane,
  ]);
  const pending = useRef({ operation: "", payload: "", revision: 0 });
  const lock = useRef(false);
  useEffect(() => {
    let live = true;
    request<PageRow[]>("production/read", "POST", { ...book, lane })
      .then((result) => {
        if (!live) return;
        const last = result.at(-1);
        let next = last ? JSON.parse(last.payload) : null;
        try {
          const draft = JSON.parse(sessionStorage.getItem(key) ?? "null");
          if (draft && draft.revision === (last?.revision ?? 0))
            next = draft.data;
        } catch {
          /* storage disabled */
        }
        if (next) set(next);
        setRows(result);
        ready(true);
      })
      .catch(() => {
        if (live) warn("Không đọc được sổ. Mở lại trước khi sửa.");
      });
    return () => {
      live = false;
    };
  }, [key, book, lane]);
  function change(patch: Partial<T>) {
    const next = { ...data, ...patch };
    set(next);
    try {
      sessionStorage.setItem(
        key,
        JSON.stringify({ revision: rows.length, data: next }),
      );
    } catch {
      warn("Cần lưu vào sổ trước khi rời trang.");
    }
  }
  async function save(next: T = data) {
    if (!loaded || lock.current) return false;
    lock.current = true;
    wait(true);
    warn("");
    const payload = JSON.stringify(next);
    if (
      pending.current.payload !== payload ||
      pending.current.revision !== rows.length
    )
      pending.current = {
        payload,
        operation: crypto.randomUUID(),
        revision: rows.length,
      };
    try {
      const result = await request<PageRow[]>("production/save", "PUT", {
        ...book,
        lane,
        ...pending.current,
      });
      setRows(result);
      set(JSON.parse(result.at(-1)!.payload));
      try {
        sessionStorage.removeItem(key);
      } catch {
        /* durable version exists */
      }
      return true;
    } catch (e) {
      warn(
        e instanceof Error && e.message === "conflict"
          ? "Đã có bản mới ở tab khác. Bản này chưa ghi. Giữ ghi chú rồi mở lại sổ."
          : "Chưa lưu được. Giữ nguyên nội dung và thử lại.",
      );
      return false;
    } finally {
      lock.current = false;
      wait(false);
    }
  }
  return { data, rows, loaded, change, save, error, busy };
}
