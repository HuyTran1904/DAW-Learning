import { useEffect, useMemo, useRef, useState } from "react";
import { BookOpen, ChevronRight, Headphones, Search, X } from "lucide-react";
import type { StudyCard } from "./models";
import "./studyShelf.css";

// Stable chapter keys, never fabricate a card if it disappeared from the live index.
const flStart = new Map([
  ["ref-fl-velocity", "Channel Rack"],
  ["ref-fl-piano", "Piano roll"],
  ["ref-fl-playlist", "Playlist"],
  ["ref-fl-mixer", "Mixer"],
]);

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
  daw,
  disabled,
}: {
  choose: (card: StudyCard) => void;
  daw: string;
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
  const [listening, setListening] = useState(false);
  const [onlyDaw, restrict] = useState(false);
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
        const response = await fetch("/api/v1/study-cards?include_terms=true&include_daw=true&include_listening=true", {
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

  const count = cards?.filter((card) => card.daw === daw).length ?? 0;
  const pairs = cards?.filter((c) => c.listening && (!onlyDaw || c.daw === daw)).length ?? 0;
  const indexed = useMemo(() => (cards ?? []).map((card) => ({
    card,
    priority: card.daw === daw
      ? (flStart.has(card.topic) ? [...flStart.keys()].indexOf(card.topic) : flStart.size)
      : flStart.size + (card.daw ? 2 : 1),
    text: words([card.objective, card.prompt, card.section, card.publisher, card.group, card.daw, flStart.get(card.topic)].join(" ")),
    aliases: (card.terms ?? []).map((term) => ({
      key: words(term),
      label: term.replace(/^(đối âm [124]) 1$/i, "$1:1").replace(/3 3 2$/, "3+3+2"),
    })),
  })).sort((a, b) => a.priority - b.priority), [cards, daw]);
  const normalized = words(query);
  // Preserve adjacent numbers and their order (3+3+2, 4:1, 3/4).
  // Prefer whole phrases before allowing a partial word while typing.
  const parts = normalized.match(/\d+(?: \d+)*|[a-z]+/g) ?? [];
  const contains = (text: string, term: string) => (" " + text + " ").includes(" " + term + " ");
  const groups = new Map<string, number>();
  const matches = indexed.flatMap(({ card, text, aliases }) => {
    if ((onlyDaw && card.daw !== daw) || (listening && !card.listening)) return [];
    const exact = normalized && contains(text, normalized);
    const alias = normalized ? aliases.find(({ key }) => contains(key, normalized)) : undefined;
    const partial = parts.every((part) =>
      /^\d/.test(part) ? contains(text, part) : text.includes(part),
    );
    if (!exact && !alias && !partial) return [];
    return [{ card, label: exact ? undefined : alias?.label, precise: !!(exact || alias) }];
  });
  const preferPhrase = normalized.includes(" ") && matches.some((m) => m.precise);
  const visible = matches.filter((m) => !preferPhrase || m.precise);
  for (const { card } of visible) {
    groups.set(card.group, (groups.get(card.group) ?? 0) + 1);
  }
  const results = group ? visible.filter(({ card }) => card.group === group) : visible;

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
          restrict(false);
          setListening(false);
          setCards(undefined);
          update("", "");
        }}
      >
        <div className="shelfHeader">
          <BookOpen aria-hidden="true" size={23} />
          <h3>Chọn bài cùng Coach</h3>
          {cards && (
            <button
              type="button"
              className="shelfDaw"
              aria-pressed={listening}
              onClick={() => {
                setListening(!listening);
                update(query, group);
                input.current?.focus();
              }}
            >
              <Headphones aria-hidden="true" size={16} />
              Có mẫu A/B · {pairs}
            </button>
          )}
          {daw && count > 0 && (
            <button
              type="button"
              className="shelfDaw"
              aria-pressed={onlyDaw}
              onClick={() => {
                restrict(!onlyDaw);
                update(query, group);
                input.current?.focus();
              }}
            >
              Chỉ {daw} · {count}
            </button>
          )}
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
                  <span>{name ? (groups.get(name) ?? 0) : visible.length}</span>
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
                    <button type="button" onClick={() => { restrict(false); setListening(false); update("", ""); input.current?.focus(); }}>
                      Xóa bộ lọc
                    </button>
                  </>
                )}
                {results.map(({ card, label }) => (
                  <button
                    key={card.topic}
                    type="button"
                    onClick={() => openLesson(card)}
                  >
                    <small>
                      {card.daw && <b className="shelfHost">{card.daw}</b>}
                      {card.listening && <b className="shelfPair">A/B</b>}
                      {flStart.get(card.topic) ?? card.group} · {card.publisher}{label && ` · ${label}`}
                    </small>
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
