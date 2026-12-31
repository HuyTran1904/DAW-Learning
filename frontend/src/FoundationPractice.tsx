import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { request } from "./http";
import type {
  DrillAnswer,
  DrillFeedback,
  DrillPrompt,
  DrillSpec,
} from "./models";
import { usePlayer, type Playback } from "./audio";
import { Keyboard, keys, names } from "./FoundationSound";
import { type BookSession, SwitchBook } from "./FoundationBook";
import type { Notebook, ReviewPlan, JournalWrite } from "./models";

type Skill = DrillSpec["skill"];
const titles = {
  ear: "Nghe lệch phách",
  grid: "Đặt tiết tấu",
  interval: "Tìm quãng",
  scale: "Dựng âm giai",
  chord: "Hợp âm",
  repair: "Tìm và sửa",
};
const lessons: Record<string, Skill> = {
  "F01.03": "grid",
  "F01.06": "ear",
  "F02.04": "interval",
  "F02.06": "scale",
  "F03.02": "chord",
  "F02.09": "repair",
};
export function PracticeLink({
  unit,
  book,
}: {
  unit: string;
  book?: Notebook;
}) {
  return lessons[unit] ? (
    <Link
      state={{ foundationBook: book }}
      to={"/learn/foundation/practice?skill=" + lessons[unit]}
    >
      Luyện · {titles[lessons[unit]]}
    </Link>
  ) : null;
}
export function Practice({ book, open }: BookSession) {
  const [params, set] = useSearchParams();
  const raw = params.get("skill") ?? "ear";
  const skill: Skill = Object.hasOwn(titles, raw) ? (raw as Skill) : "ear";
  const seed = Math.max(
    0,
    Math.min(999999, Number(params.get("seed") ?? 1) | 0),
  );
  return (
    <PracticeRound
      key={JSON.stringify([skill, seed, book])}
      book={book}
      open={open}
      skill={skill}
      seed={seed}
      go={(k, s) => set({ skill: k, seed: String(s) })}
    />
  );
}
function PracticeRound({
  book,
  open,
  skill: k,
  seed,
  go,
}: DrillSpec & {
  book: Notebook;
  open: (b: Notebook) => void;
  go: (k: Skill, s: number) => void;
}) {
  const [plans, refresh] = useState<ReviewPlan[]>([]);
  const plan = plans.find((x) => x.skill === k);
  const [application, applyAt] = useState(0);
  const [t, set] = useState<DrillPrompt>(),
    [error, warn] = useState("");
  const [v, edit] = useState<number[]>(() =>
    Array(
      { grid: 16, scale: 7, interval: 4, ear: 2, chord: 1, repair: 2 }[k],
    ).fill(k === "grid" ? 0 : -9),
  );
  const [other, second] = useState<number[]>([]),
    [part, change] = useState(0);
  const [hint, help] = useState(seed === 0 ? 1 : 0),
    [result, say] = useState<DrillFeedback>();
  const [heard, hear] = useState(0),
    [busy, wait] = useState(false);
  const p = usePlayer(() => {});
  const actions = useRef<HTMLDivElement>(null);
  const ready =
    !!t &&
    !p.deviceError &&
    (heard & ((1 << t.sounds.length) - 1)) === (1 << t.sounds.length) - 1 &&
    (k !== "repair" || !!(heard & 4));
  useEffect(() => {
    Promise.all([
      request<DrillPrompt>("foundation/task", "POST", { skill: k, seed }),
      request<ReviewPlan[]>("foundation/reviews", "POST", book),
    ])
      .then(([prompt, rows]) => {
        const prev = rows
          .find((x) => x.skill === k)
          ?.recent.slice()
          .reverse()
          .find((e) => e.request.answer.seed === seed);
        const a = prev?.request.answer;
        if (a?.seed === seed) {
          edit(a.values);
          applyAt(a.application_bar ?? 0);
          second(a.other ?? []);
          help(a.hint);
          if (prev?.request.action === "check") say(prev.feedback);
        }
        refresh(rows);
        set(prompt);
      })
      .catch(() => warn("Không mở được bài. Thử tải lại."));
  }, [k, seed, book]);
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (
        e.ctrlKey ||
        e.metaKey ||
        e.altKey ||
        e.repeat ||
        (e.target as HTMLElement)?.closest("input,select,textarea,dialog")
      )
        return;
      if (e.key === "Escape") p.stop();
      if (
        ["1", "2"].includes(e.key) ||
        (e.code === "Space" &&
          !(e.target as HTMLElement)?.closest("button,a,summary"))
      ) {
        e.preventDefault();
        if (e.code === "Space" && p.playing) p.stop();
        else
          actions.current
            ?.querySelectorAll("button")
            [e.key === "2" ? 1 : 0]?.click();
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  if (!t) return <p role="status">{error || "Đang mở đề…"}</p>;
  function update(next: number[]) {
    if (k === "repair" && p.playing === "B") p.stop();
    say(undefined);
    edit(next);
    if (k === "repair") hear((n) => n & 1);
  }
  function put(i: number, n: number) {
    const a = [...v];
    a[i] = n;
    update(a);
  }
  const field = (i: number, label: string, options: string[], offset = 1) => (
    <label>
      {label}
      <select value={v[i]} onChange={(e) => put(i, +e.target.value)}>
        <option value={-9}>Chọn…</option>
        {options.map((x, j) => (
          <option key={j} value={j + offset}>
            {x}
          </option>
        ))}
      </select>
    </label>
  );
  const nums = ["1", "2", "3", "4"];
  const selected =
    k === "chord"
      ? part
        ? other
        : v.slice(1)
      : k === "repair"
        ? v.slice(1)
        : v.slice(0, 1);
  function press(n: number) {
    p.play(keys([n]), String(n), false);
    if (k !== "chord") {
      put(k === "repair" ? 1 : 0, n);
      return;
    }
    const list = selected.includes(n)
      ? selected.filter((x) => x !== n)
      : [...selected, n].slice(0, 8);
    say(undefined);
    if (part) second(list);
    else update([v[0], ...list]);
  }
  function preview(): Playback {
    if (k === "scale")
      return keys([
        t!.anchor,
        ...v.map(
          (_, i) => t!.anchor + v.slice(0, i + 1).reduce((a, b) => a + b, 0),
        ),
      ]);
    if (k === "repair")
      return keys(
        t!.sounds[0].notes.map((n, i) => (v[0] === i + 1 ? v[1] : n.pitch)),
      );
    if (k === "interval") return keys([t!.anchor, v[0]]);
    if (k === "chord")
      return {
        ...keys(v.slice(1), true),
        beats: 4,
        notes: [
          ...keys(v.slice(1), true).notes,
          ...keys(other, true).notes.map((x) => ({ ...x, tick: 960 })),
        ],
      };
    return {
      ...keys([]),
      beats: 4,
      bpm: 74,
      notes: v.flatMap((length, i) =>
        length
          ? [{ ...keys([60]).notes[0], tick: i * 120, length: length * 120 }]
          : [],
      ),
    };
  }
  async function submit(
    listening: DrillAnswer["listening"],
    action: JournalWrite["action"] = "check",
  ) {
    if (busy) return;
    wait(true);
    warn("");
    const answer: DrillAnswer = {
      skill: k,
      seed,
      values: v,
      other,
      hint: action === "hint" ? hint + 1 : hint,
      listening,
      application_bar: application,
    };
    try {
      const rows = await request<ReviewPlan[]>("foundation/record", "PUT", {
        ...book,
        operation: crypto.randomUUID(),
        answer,
        action,
      });
      refresh(rows);
      if (action === "hint") help(hint + 1);
      if (action === "check") {
        const event = rows.find((x) => x.skill === k)?.last;
        if (event?.request.answer.seed === seed) say(event.feedback);
        else
          say(await request<DrillFeedback>("foundation/check", "POST", answer));
      }
    } catch {
      warn("Chưa ghi được kết quả. Giữ nguyên bài rồi thử lại.");
    } finally {
      wait(false);
    }
  }
  const canPreview =
    k === "scale" || k === "repair"
      ? !v.includes(-9)
      : k === "interval"
        ? v[0] > 0
        : k === "grid"
          ? v.some(Boolean)
          : v.length > 1;
  return (
    <>
      <section>
        <div className="fd-row">
          {Object.entries(titles).map(([s, title]) => (
            <button
              key={s}
              aria-pressed={s === k}
              onClick={() => go(s as Skill, 1)}
            >
              {title}
            </button>
          ))}
        </div>
        <h2>
          {seed ? "Tự làm" : "Có hướng dẫn"} · {titles[k]}
        </h2>
        <p>{t.task}</p>
        <div className="fd-row" ref={actions}>
          {t.sounds.map((x, i) => (
            <button
              key={i}
              aria-pressed={p.playing === x.label}
              onClick={() =>
                p.play(
                  { ...x, unit: 4, bpm: x.bpm ?? 96, ppq: x.ppq ?? 480 },
                  x.label,
                  false,
                  undefined,
                  false,
                  () => hear((n) => n | (1 << i)),
                )
              }
            >
              Nghe {x.label}
              {heard & (1 << i) ? " ✓" : ""}
            </button>
          ))}
          {k !== "ear" && (
            <button
              disabled={!canPreview}
              onClick={() =>
                p.play(preview(), "B", false, undefined, false, () =>
                  hear((n) => n | 4),
                )
              }
            >
              Nghe B của tôi
            </button>
          )}
          <button onClick={p.stop}>Dừng</button>
          <small>1 / 2 · Space · Esc</small>
        </div>
        <fieldset disabled={busy}>
          {k === "ear" && (
            <div className="fd-answers">
              {field(0, "Ô nhịp", nums)}
              {field(1, "Phách", nums)}
            </div>
          )}
          {k === "grid" && (
            <div className="fd-grid">
              {v.map((n, i) => (
                <button
                  key={i}
                  aria-pressed={!!n}
                  aria-label={"Bước " + (i + 1) + " dài " + n}
                  onClick={() => put(i, (n + 1) % 3)}
                >
                  {i + 1}
                  <br />
                  {n || "–"}
                </button>
              ))}
            </div>
          )}
          {k === "scale" && (
            <div className="fd-answers">
              {v.map((_, i) => (
                <div key={i}>{field(i, "Bước " + (i + 1), ["1", "2"])}</div>
              ))}
            </div>
          )}
          {k === "interval" && (
            <div className="fd-answers">
              <label>
                Hướng
                <select value={v[1]} onChange={(e) => put(1, +e.target.value)}>
                  <option value={-9}>Chọn…</option>
                  <option value={1}>Lên</option>
                  <option value={-1}>Xuống</option>
                </select>
              </label>
              {field(
                2,
                "Bán âm",
                Array.from({ length: 12 }, (_, i) => String(i + 1)),
              )}
              {field(3, "Viết nốt đích", t.spellings, 0)}
            </div>
          )}
          {k === "chord" && (
            <div className="fd-row">
              {field(0, "Gốc bậc ii", names, 0)}
              <button aria-pressed={!part} onClick={() => change(0)}>
                Bậc ii
              </button>
              <button aria-pressed={!!part} onClick={() => change(1)}>
                Khối tiếp theo
              </button>
            </div>
          )}
          {k === "repair" && field(0, "Vị trí sai", nums)}
          {["chord", "repair", "interval"].includes(k) && (
            <>
              <Keyboard base={48} count={36} notes={selected} press={press} />
              <output>
                {selected
                  .filter((x) => x > 0)
                  .map((x) => names[x % 12] + " " + x)
                  .join(" · ") || "Chọn trên phím đàn"}
              </output>
            </>
          )}
        </fieldset>
        <div className="fd-row">
          <button
            className="fd-primary"
            disabled={busy || !ready}
            onClick={() => submit("heard")}
          >
            Kiểm tra
          </button>
          <button
            disabled={busy}
            onClick={() => submit(p.deviceError ? "device" : "unsure")}
          >
            Mình chưa nghe ra
          </button>
        </div>
        {!ready && (
          <small>
            Nghe trọn mẫu
            {t.sounds.length === 2
              ? " A và B"
              : k === "repair"
                ? " và bản B sau sửa"
                : ""}{" "}
            trước khi kiểm.
          </small>
        )}
        {p.deviceError && (
          <p role="alert">{p.deviceError} Chưa kiểm phần nghe.</p>
        )}
        {error && <p role="alert">{error}</p>}
      </section>
      <aside>
        <h2>Thử lại có chủ đích</h2>
        {result && <p role="status">{result.detail}</p>}
        {k === "chord" &&
          plan?.round === 2 &&
          plan.due * 1000 <= Date.now() && (
            <label>
              Ô đã áp dụng trên bản đệm cá nhân · tự khai
              <select
                value={application}
                onChange={(e) => applyAt(+e.target.value)}
              >
                <option value={0}>Chưa thử</option>
                {Array.from({ length: 16 }, (_, i) => (
                  <option key={i}>{i + 1}</option>
                ))}
              </select>
            </label>
          )}
        {result?.code === "third" && k === "chord" && (
          <div className="fd-row">
            {[6, 5].map((step) => (
              <button
                key={step}
                onClick={() =>
                  p.play(
                    keys([t.anchor + 2, t.anchor + step, t.anchor + 9], true),
                    "third" + step,
                    false,
                  )
                }
              >
                Nghe với {names[(t.anchor + step) % 12]}
              </button>
            ))}
          </div>
        )}
        <div className="fd-row">
          <button onClick={() => go(k, 0)}>Xem mẫu</button>
          <button onClick={() => go(k, Math.max(plan?.seed ?? 1, seed + 1))}>
            Đề mới
          </button>
        </div>
        <p>{hint ? "Có trợ giúp · không tính tự làm" : "Gợi ý đang tắt"}</p>
        <button
          disabled={hint === 2 || busy}
          onClick={() => submit("pending", "hint")}
        >
          Gợi ý {hint}/2
        </button>
        {t.hints.slice(0, hint).map((x) => (
          <p key={x}>{x}</p>
        ))}
        <p>
          <Link
            state={{ resumeStudy: true, book }}
            to={"/learn/self/" + t.lesson}
          >
            Về bài · {t.lesson}
          </Link>
        </p>
        {k === "chord" && (
          <Link state={{ resumeStudy: true, book }} to="/learn/self/F03.03">
            Thử giữ nốt chung trên bản đệm
          </Link>
        )}
        <p>Chỉ kiểm đúng đề. Cách dùng trong nhạc do bạn chọn.</p>
        <SwitchBook book={book} open={open} />
        {plan && (
          <>
            {(!result || !plan.stage.startsWith("Cần sửa")) && (
              <p>{plan.stage}</p>
            )}
            {plan.last && (
              <small>
                Đề {plan.last.request.answer.seed} · lần thử {plan.last.attempt}{" "}
                · {new Date(plan.last.at * 1000).toLocaleDateString("vi-VN")}
              </small>
            )}
            {plan.due > 0 && (
              <>
                <small>
                  Ôn {plan.round === 1 ? "sau 48 giờ" : "sau 7 ngày"} ·{" "}
                  {new Date(plan.due * 1000).toLocaleString("vi-VN")}
                </small>
                {plan.due * 1000 <= Date.now() && (
                  <div className="fd-row">
                    <button onClick={() => go(k, plan.seed)}>Ôn đề khác</button>
                    <button
                      disabled={busy}
                      onClick={() => submit("pending", "postpone")}
                    >
                      Hoãn 24 giờ
                    </button>
                  </div>
                )}
                {k === "chord" && plan.round >= 2 && (
                  <p>
                    Giữ nốt chung khi đổi hợp âm trên bản đệm cá nhân. Ghi lại ô
                    chuyển trong{" "}
                    <Link to="/learn/foundation/piece">bài 16 ô</Link>. Phần vận
                    dụng cần đối chiếu riêng.
                  </p>
                )}
              </>
            )}
          </>
        )}
        <details>
          <summary>Lịch theo kỹ năng</summary>
          {plans.map((row) => (
            <p key={row.skill}>
              <button onClick={() => go(row.skill, row.seed)}>
                {titles[row.skill]}
              </button>{" "}
              · {row.stage}{" "}
              {row.due ? new Date(row.due * 1000).toLocaleString("vi-VN") : ""}
            </p>
          ))}
        </details>
        {!!plan?.recent.length && (
          <details>
            <summary>Nhật ký gần đây</summary>
            {plan.recent
              .slice()
              .reverse()
              .map((e) => (
                <p key={e.request.operation}>
                  Đề {e.request.answer.seed} · lần {e.attempt} · gợi ý{" "}
                  {e.request.answer.hint} ·{" "}
                  {e.request.action === "hint"
                    ? "Đã mở gợi ý"
                    : e.feedback.detail}
                  {!!e.request.answer.application_bar &&
                    " · tự khai ô " + e.request.answer.application_bar}
                </p>
              ))}
          </details>
        )}
      </aside>
    </>
  );
}
