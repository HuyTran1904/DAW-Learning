import { useEffect, useMemo, useRef, useState } from "react";
import { BookOpen, ChevronRight, Search, X } from "lucide-react";
import type { StudyCard } from "./models";
import "./studyShelf.css";

function words(value: string) {
  return value
    .toLowerCase()
    .replaceAll("đ", "d")
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}

export function StudyShelf({
  choose,
  disabled,
}: {
  choose: (card: StudyCard) => void;
  disabled: boolean;
}) {
  const modal = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);
  const [attempt, retry] = useState(0);
  const [cards, setCards] = useState<StudyCard[]>();
  const [error, fail] = useState(false);
  const [query, find] = useState("");
  const [group, filter] = useState("");

  useEffect(() => {
    if (!open) return;
    const controller = new AbortController();
    const timeout = setTimeout(() => {
      controller.abort();
      fail(true);
    }, 15000);
    async function load() {
      try {
        const response = await fetch("/api/v1/study-cards", {
          signal: controller.signal,
        });
        if (!response.ok) throw Error();
        const data: StudyCard[] = await response.json();
        if (!Array.isArray(data) || !data.every((c) =>
          c && /^ref-[a-z0-9-]+$/.test(c.topic) &&
          [c.objective, c.publisher, c.group, c.section, c.prompt].every(
            (v) => typeof v === "string" && v.length > 0,
          ))) throw Error();
        if (!controller.signal.aborted) setCards(data);
      } catch {
        if (!controller.signal.aborted) fail(true);
      } finally {
        clearTimeout(timeout);
      }
    }
    void load();
    return () => {
      clearTimeout(timeout);
      controller.abort();
    };
  }, [open, attempt]);

  const indexed = useMemo(() => (cards ?? []).map((card) => ({
    card,
    text: words([card.objective, card.prompt, card.section, card.publisher, card.group].join(" ")),
  })), [cards]);
  const terms = words(query).split(" ");
  const groups = new Map<string, number>();
  const matches = indexed.filter(({ card, text }) => {
    if (!terms.every((term) => text.includes(term))) return false;
    groups.set(card.group, (groups.get(card.group) ?? 0) + 1);
    return true;
  });
  const results = group ? matches.filter(({ card }) => card.group === group) : matches;

  function openLesson(card: StudyCard) {
    modal.current?.close();
    choose(card);
  }

  function update(text: string, category: string) {
    find(text);
    filter(category);
    list.current?.scrollTo(0, 0);
  }

  return (
    <>
      <button
        type="button"
        disabled={disabled}
        onClick={() => {
          setCards(undefined);
          fail(false);
          setOpen(true);
          modal.current?.showModal();
          input.current?.focus();
        }}
      >
        Tìm bài học
      </button>
      <dialog
        ref={modal}
        className="studyShelf"
        aria-label="Tìm bài học"
        onKeyDown={(event) => {
          if (event.key === "Escape") {
            event.preventDefault();
            event.stopPropagation();
            modal.current?.close();
          }
        }}
        onClose={() => {
          setOpen(false);
          setCards(undefined);
          update("", "");
        }}
      >
        <div className="shelfHeader">
          <BookOpen aria-hidden="true" size={23} />
          <h3>Chọn bài cùng Coach</h3>
          <button type="button" aria-label="Đóng danh sách bài" onClick={() => modal.current?.close()}>
            <X size={19} />
          </button>
        </div>
        <label className="shelfSearch">
          <Search size={18} aria-hidden="true" />
          <input
            type="search"
            ref={input}
            aria-label="Tìm theo kỹ năng, câu hỏi hoặc nguồn"
            placeholder="Thử tìm “trống”, “hợp âm” hoặc “Pro-Q”"
            value={query}
            onChange={(e) => update(e.target.value, group)}
            onKeyDown={(event) => {
              if (event.nativeEvent.isComposing || !results.length) return;
              if (event.key === "Enter" || event.key === "ArrowDown") {
                event.preventDefault();
                if (event.key === "Enter" && results.length === 1)
                  openLesson(results[0].card);
                else list.current?.querySelector("button")?.focus();
              }
            }}
          />
        </label>
        {error ? (
          <div role="alert">
            <p>Chưa đọc được danh sách bài trên máy.</p>
            <button type="button" onClick={() => { fail(false); retry((n) => n + 1); }}>
              Tải lại danh sách
            </button>
          </div>
        ) : !cards ? (
          <p role="status">Đang kiểm tra các bài có nguồn…</p>
        ) : (
          <div className="shelfContent">
            <div className="shelfTopics" role="group" aria-label="Nhóm kỹ năng">
              {["", ...new Set(cards.map((c) => c.group))].map((name) => (
                <button
                  type="button"
                  key={name}
                  aria-pressed={name === group}
                  onClick={() => update(query, name)}
                >
                  {name || "Tất cả"}
                  <span>{name ? (groups.get(name) ?? 0) : matches.length}</span>
                </button>
              ))}
            </div>
            <div className="shelfResults">
              <small role="status">
                {results.length} bài
                {results.length === 1 ? " · Nhấn Enter để mở bài" :
                  results.length > 1 ? " · Nhấn ↓ để đến kết quả đầu tiên" : ""}
              </small>
              <div ref={list} className="shelfItems">
                {results.length === 0 && (
                  <>
                    <p>Không tìm thấy bài phù hợp với bộ lọc này.</p>
                    <button type="button" onClick={() => { update("", ""); input.current?.focus(); }}>
                      Xóa bộ lọc
                    </button>
                  </>
                )}
                {results.map(({ card }) => (
                  <button
                    key={card.topic}
                    type="button"
                    onClick={() => openLesson(card)}
                  >
                    <small>{card.group} · {card.publisher}</small>
                    <strong>{card.objective}</strong>
                    <span>{card.prompt}</span>
                    <ChevronRight size={18} aria-hidden="true" />
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}
      </dialog>
    </>
  );
}
