import { useEffect, useMemo, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import type { Notebook } from "./models";
import { last } from "./studyMemory";
import { bookOf, selected } from "./work16";

const storage = "foundation.book";
export function currentBook(): Notebook {
  try {
    const saved = JSON.parse(localStorage.getItem(storage) ?? "null");
    if (typeof saved?.profile === "string" && typeof saved.project === "string")
      return bookOf(saved);
  } catch {
    /* no browser shortcut */
  }
  return bookOf(
    selected() ?? last().book ?? { profile: "Cá nhân", project: "Bản đầu" },
  );
}
export type BookSession = { book: Notebook; open: (book: Notebook) => void };
export function useFoundationBook(): BookSession {
  const route = useLocation();
  const navigate = useNavigate();
  const [fallback, setFallback] = useState(currentBook);
  const candidate = route.state?.foundationBook;
  const profile =
    typeof candidate?.profile === "string" ? candidate.profile.trim() : "";
  const project =
    typeof candidate?.project === "string" ? candidate.project.trim() : "";
  const chosen = useMemo(
    () => (profile && project ? { profile, project } : null),
    [profile, project],
  );
  const book = chosen ?? fallback;
  useEffect(() => {
    if (!chosen) return;
    setFallback(chosen);
    try {
      localStorage.setItem(storage, JSON.stringify(chosen));
    } catch {
      /* session only */
    }
  }, [chosen]);
  return {
    book,
    open: (next) =>
      navigate(
        { pathname: route.pathname, search: route.search },
        { state: { foundationBook: next }, replace: true },
      ),
  };
}
export function SwitchBook({
  book,
  open,
}: {
  book: Notebook;
  open: (b: Notebook) => void;
}) {
  const [profile, who] = useState(book.profile),
    [project, what] = useState(book.project);
  return (
    <details>
      <summary>
        Sổ · {book.profile} / {book.project}
      </summary>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!profile.trim() || !project.trim()) return;
          const b = { profile: profile.trim(), project: project.trim() };
          open(b);
        }}
      >
        <label>
          Hồ sơ luyện
          <input
            required
            value={profile}
            maxLength={48}
            onChange={(e) => who(e.target.value)}
          />
        </label>
        <label>
          Tác phẩm
          <input
            required
            value={project}
            maxLength={60}
            onChange={(e) => what(e.target.value)}
          />
        </label>
        <button>Mở sổ này</button>
      </form>
    </details>
  );
}
