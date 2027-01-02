import { SkillTrials, Diagnose } from "./SkillTrials";
import { BackToSession, useRoundPoint } from "./SessionFocus";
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
import { SendClip } from "./VoicingLab";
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
      key={JSON.stringify([skill, seed, book, params.get("mode")])}
      exam={params.get("mode") === "exam"}
      book={book}
      open={open}
      skill={skill}
      seed={seed}
      go={(k, s, mode) =>
        set({
          skill: k,
          seed: String(s),
          mode: mode ?? params.get("mode") ?? "practice",
        })
      }
    />
  );
}
function PracticeRound({
  book,
  open,
  skill: k,
  seed,
  exam,
  go,
}: DrillSpec & {
  book: Notebook;
  open: (b: Notebook) => void;
  exam: boolean;
  go: (k: Skill, s: number, mode?: string) => void;
}) {
  const [plans, refresh] = useState<ReviewPlan[]>([]);
  const plan = plans.find((x) => x.skill === k);
  const session = k === "ear" && seed >= 4000 && seed < 4140;
  const [slow, slower] = useState(false);
  const [preference, prefer] = useState("");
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
    (k !== "repair" || !!t.choices?.length || !!(heard & 4));
  useEffect(() => {
    Promise.all([
      request<DrillPrompt>("foundation/task", "POST", { skill: k, seed }),
      request<ReviewPlan[]>("foundation/record", "PUT", {
        ...book,
        operation: crypto.randomUUID(),
        action: "view",
        answer: { skill: k, seed, hint: 0, listening: "pending", values: [] },
      }).catch(() =>
        request<ReviewPlan[]>("foundation/reviews?seed=" + seed, "POST", book),
      ),
    ])
      .then(([prompt, rows]) => {
        if (prompt.keyboard_scale || prompt.choices?.length) edit([]);
        const prev = rows.find((x) => x.skill === k)?.current;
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
  useRoundPoint(book, k, seed, hint, heard, exam, !!t);
  if (!t) return <p role="status">{error || "Đang mở đề…"}</p>;
  const recognition = !!t.choices?.length;
  const scaleKeys = !!t.keyboard_scale;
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
    if (scaleKeys) {
      if (v.length < 8) update([...v, n]);
      return;
    }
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
    if (scaleKeys) return keys(v);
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
      bpm: t!.sounds[0].bpm ?? 74,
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
        mode: !seed
          ? "example"
          : exam && !plan?.assisted && action !== "hint"
            ? "exam"
            : "practice",
      });
      refresh(rows);
      if (action === "hint") help(hint + 1);
      if (action === "check") {
        const event = rows.find((x) => x.skill === k)?.current;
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
  const canPreview = scaleKeys
    ? v.length > 0
    : k === "scale" || k === "repair"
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
        <div className="fd-row">
          <select
            aria-label="Mức thử"
            value={recognition ? 3000 : seed >= 2000 && seed < 3000 ? 2000 : 1}
            onChange={(e) => go(k, +e.target.value)}
          >
            <option value={3000}>Nhận biết</option>
            <option value={1}>Tự dựng / sửa</option>
            <option value={2000}>Vận dụng</option>
          </select>
          <button aria-pressed={!seed} onClick={() => go(k, 0, "practice")}>
            Làm theo mẫu
          </button>
          <button
            aria-pressed={!!seed && !exam}
            onClick={() => go(k, seed || 1, "practice")}
          >
            Tự luyện
          </button>
          <button
            aria-pressed={!!seed && exam && !plan?.assisted}
            onClick={() =>
              go(
                k,
                plan?.assisted || plan?.current ? plan.seed : seed || 1,
                "exam",
              )
            }
          >
            Vào kiểm tra
          </button>
        </div>
        <h2>
          {seed
            ? plan?.assisted
              ? "Luyện có hỗ trợ"
              : exam
                ? "Đang kiểm tra"
                : "Tự làm"
            : "Có hướng dẫn"}{" "}
          · {session ? "Luyện tai" : titles[k]}
        </h2>
        {session && (
          <div className="fd-row">
            <select
              aria-label="Trọng tâm nghe"
              value={Math.floor((seed - 4000) / 14)}
              onChange={(e) => go("ear", 4000 + 14 * Number(e.target.value))}
            >
              {[
                "Cao và thấp",
                "Đường nét",
                "Hai quãng gần",
                "Trưởng và thứ",
                "Đảo một",
                "Vị trí tiếng vỗ",
                "Khoảng nghỉ",
                "Nhóm nhịp",
                "Đường bass",
                "So hai câu",
              ].map((x, i) => (
                <option key={x} value={i}>
                  {x}
                </option>
              ))}
            </select>
            <button
              aria-pressed={slow}
              onClick={() => {
                p.stop();
                hear(0);
                slower(!slow);
              }}
            >
              Nghe chậm
            </button>
            <button onClick={() => go("ear", 3000)}>Sớm hay trễ</button>
          </div>
        )}
        <p>{t.task}</p>
        <div className="fd-row" ref={actions}>
          {t.sounds.map((x, i) => (
            <button
              key={i}
              aria-pressed={p.playing === x.label}
              onClick={() =>
                p.play(
                  {
                    ...x,
                    unit: 4,
                    bpm: (x.bpm ?? 96) * (slow ? 0.75 : 1),
                    ppq: x.ppq ?? 480,
                    targetRms: recognition ? 0.035 : undefined,
                  },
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
          {k !== "ear" && !recognition && (
            <button
              disabled={!canPreview || (k === "repair" && !(heard & 1))}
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
          {recognition ? (
            <div className="fd-row">
              {t.choices?.map((x, i) => (
                <button
                  key={x}
                  aria-pressed={v[0] === i}
                  onClick={() => update([i])}
                >
                  {x}
                </button>
              ))}
            </div>
          ) : (
            <>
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
              {scaleKeys && (
                <>
                  <Keyboard base={48} count={36} notes={v} press={press} />
                  <output>
                    {v
                      .map(
                        (n) =>
                          (t.key_names?.[n % 12] ?? names[n % 12]) + " " + n,
                      )
                      .join(" · ")}
                  </output>
                  <button onClick={() => update(v.slice(0, -1))}>
                    Bỏ nốt cuối
                  </button>
                </>
              )}
              {k === "scale" && !scaleKeys && (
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
                    <select
                      value={v[1]}
                      onChange={(e) => put(1, +e.target.value)}
                    >
                      <option value={-9}>Chọn…</option>
                      <option value={1}>Lên</option>
                      <option value={-1}>Xuống</option>
                      <option value={0}>Cùng cao độ</option>
                    </select>
                  </label>
                  {field(
                    2,
                    "Bán âm",
                    Array.from({ length: 13 }, (_, i) => String(i)),
                    0,
                  )}
                  {field(3, "Viết nốt đích", t.spellings, 0)}
                </div>
              )}
              {k === "chord" && (
                <div className="fd-row">
                  {field(
                    0,
                    seed >= 2000 ? "Gốc hợp âm" : "Gốc bậc ii",
                    t.key_names?.length ? t.key_names : names,
                    0,
                  )}
                  <button aria-pressed={!part} onClick={() => change(0)}>
                    {seed >= 2000 ? "Khối đầu" : "Bậc ii"}
                  </button>
                  <button aria-pressed={!!part} onClick={() => change(1)}>
                    Khối tiếp theo
                  </button>
                </div>
              )}
              {k === "repair" && field(0, "Vị trí sai", nums)}
              {["chord", "repair", "interval"].includes(k) && (
                <>
                  <Keyboard
                    base={48}
                    count={36}
                    notes={selected}
                    press={press}
                  />
                  <output>
                    {selected
                      .filter((x) => x > 0)
                      .map(
                        (x) =>
                          (t.key_names?.[x % 12] ?? names[x % 12]) + " " + x,
                      )
                      .join(" · ") || "Chọn trên phím đàn"}
                  </output>
                </>
              )}
            </>
          )}
        </fieldset>
        <div className="fd-row">
          <button
            className="fd-primary"
            disabled={busy || !ready || (recognition && !v.length)}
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
              : k === "repair" && !recognition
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
        <BackToSession book={book} />
        <SkillTrials book={book} plans={plans} />
        {plan?.recurring && (
          <details>
            <summary>Vì sao mình học bài này?</summary>
            <p>Hai đề đã nghe có cùng lỗi. {plan.correction}</p>
            {!!plan.challenge && (
              <button onClick={() => go(k, plan.challenge!, "exam")}>
                Xác nhận với đề mới
              </button>
            )}
          </details>
        )}
        {k === "scale" && plan && (
          <details open>
            <summary>Âm giai · tự dựng đúng {plan.independent} đề phím</summary>
            <p>
              Công thức nhớ đúng {plan.formulas}/2 · nhận biết bằng tai{" "}
              {plan.recognized} đề.
            </p>
            {plan.legacy_scale && (
              <p>Sổ cũ giữ mốc ôn. Phần dựng phím cần xác nhận riêng.</p>
            )}
            <button
              onClick={() =>
                go(k, plan.seed >= 2000 && plan.seed < 3000 ? plan.seed : 2000)
              }
            >
              Dựng bằng phím
            </button>
            <Link to="/learn/foundation/piece">
              Dùng trong câu nhạc · xem Mốc dự án
            </Link>
          </details>
        )}
        <Diagnose
          skill={k}
          seed={seed}
          values={v}
          prompt={t}
          result={result}
          play={(score) => p.play(score, "So bậc", false)}
        />
        {result && (
          <p role="status" data-passed={result.code === "ok"}>
            {result.detail}
          </p>
        )}
        {session && result && result.code !== "unheard" && (
          <>
            {t.after?.map((x) => (
              <button
                key={x.label}
                onClick={() =>
                  p.play(
                    {
                      ...x,
                      unit: 4,
                      ppq: 480,
                      bpm: slow ? 72 : 96,
                      targetRms: 0.035,
                    },
                    x.label,
                    false,
                  )
                }
              >
                {x.label}
              </button>
            ))}
            {seed >= 4126 && (
              <div className="fd-row">
                Bạn thích bản nào? · tự chọn{" "}
                {["A", "B"].map((x) => (
                  <button
                    key={x}
                    aria-pressed={x === preference}
                    onClick={() => prefer(x)}
                  >
                    {x}
                  </button>
                ))}
              </div>
            )}
            <small>
              Đã phát đủ chưa xác nhận nghe rõ. Sở thích không tính điểm.
            </small>
          </>
        )}
        {!session && (
          <Link
            to={
              "/learn/foundation/practice?skill=ear&seed=" +
              {
                grid: 4084,
                ear: 4070,
                interval: 4028,
                scale: 4000,
                chord: result?.code === "bass" ? 4112 : 4042,
                repair: 4126,
              }[k]
            }
          >
            Luyện tai theo bài này
          </Link>
        )}
        {!recognition && k === "grid" && v.some(Boolean) && (
          <SendClip
            book={book}
            layer="rhythm"
            notes={preview().notes.map((n) => ({
              ...n,
              pitch: 39,
              track: "Clap",
            }))}
          />
        )}
        {k === "repair" && !recognition && canPreview && (
          <SendClip book={book} layer="line" notes={preview().notes} />
        )}
        {!recognition && k === "chord" && v.length > 1 && (
          <>
            <button
              onClick={() =>
                p.play(
                  keys([
                    Math.min(...v.slice(1)),
                    ...(other.length ? [Math.min(...other)] : []),
                  ]),
                  "Bass",
                  false,
                )
              }
            >
              Nghe đường bass
            </button>
            <SendClip book={book} layer="voicing" notes={preview().notes} />
          </>
        )}
        {k === "chord" && plan?.round === 2 && plan.ready && (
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
          <button
            disabled={plan?.exhausted}
            onClick={() => go(k, plan?.seed ?? 1)}
          >
            Đề mới
          </button>
        </div>
        {plan?.assisted && !!seed && (
          <p>Đề đã có trợ giúp hoặc đã sửa. Chọn đề mới để tự kiểm.</p>
        )}
        {plan?.confirmation && <p>Lưới cũ · Cần xác nhận lại bằng đề mới</p>}
        {plan?.exhausted && (
          <Link to="/learn/foundation/piece">
            Vận dụng trên bản 16 ô ·{" "}
            {
              {
                ear: "so điểm nhấn ở ô 1 và 9",
                grid: "thay một cú trống trong tám ô",
                chord: "đổi thế đảo ở ô 2",
                scale: "thử hai kết theo bậc",
                interval: "đổi quãng cuối câu",
                repair: "chỉ ô sửa giữa A và B",
              }[k]
            }
          </Link>
        )}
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
                {titles[k]} · lần thử {plan.last.attempt} ·{" "}
                {new Date(plan.last.at * 1000).toLocaleDateString("vi-VN")}
              </small>
            )}
            {plan.due > 0 && (
              <>
                <small>
                  Ôn{" "}
                  {plan.retry
                    ? "củng cố sau 24 giờ"
                    : plan.round === 1
                      ? "sau 48 giờ"
                      : "sau 7 ngày"}{" "}
                  · {new Date(plan.due * 1000).toLocaleString("vi-VN")}
                </small>
                {plan.ready && (
                  <div className="fd-row">
                    <button onClick={() => go(k, plan.seed, "exam")}>
                      Ôn đề khác
                    </button>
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
                  <time data-mono>
                    {new Date(e.at * 1000).toLocaleString("vi-VN")}
                  </time>{" "}
                  · lần {e.attempt} · gợi ý {e.request.answer.hint} ·{" "}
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
