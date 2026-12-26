import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { styleBriefs } from "./styleBriefs";
import { request } from "./http";
import type { UnitCard, RecordEntry, Calendar, Library } from "./models";
import { reviewDates } from "./studyReview";
import { last } from "./studyMemory";
import "./home10.css";

const prefs = "study.preferences.10";
const questions = [
  ["Bạn đã từng sử dụng DAW chưa?", ["Chưa từng", "Đã thử", "Đã làm beat"]],
  ["Bạn dùng DAW nào?", ["FL Studio", "Chưa cài", "DAW khác"]],
  ["Bạn muốn học thể loại nào?", styleBriefs.map((s) => s[0])],
  [
    "Bạn có thiết bị gì?",
    ["Chuột và loa", "Tai nghe", "Bàn phím MIDI", "Chưa có đầu ra"],
  ],
  ["Bạn có bao nhiêu phút mỗi ngày?", ["15", "30", "45", "60", "90"]],
  [
    "Mục tiêu hiện tại?",
    ["Nghe tiếng đầu tiên", "Làm beat", "Hoàn thiện demo"],
  ],
] as const;
function read() {
  try {
    const value = JSON.parse(localStorage.getItem(prefs) || "null");
    if (value === "skip") return [];
    if (
      Array.isArray(value) &&
      value.length === questions.length &&
      questions.every((q, i) => (q[1] as readonly string[]).includes(value[i]))
    )
      return value as string[];
  } catch {
    /* Optional browser preferences. */
  }
  return null;
}
export function studyPlan(
  cards: UnitCard[],
  rows: RecordEntry[],
  id: string,
  first: string,
  now: number,
) {
  const grouped = new Map<string, RecordEntry[]>();
  for (const row of rows) {
    const key = row.entry.unit;
    const list = grouped.get(key) ?? [];
    list.push(row);
    grouped.set(key, list);
  }
  const checked = new Set(
    rows
      .filter((r) => r.entry.state === "checked" && r.entry.brief === 1)
      .map((r) => r.entry.unit),
  );
  const dues = [...grouped]
    .flatMap(([unit, h]) =>
      reviewDates(h)
        .filter(
          (r) =>
            !r.done &&
            r.at <= now &&
            (r.challenge !== "week" || h.some((v) => v.entry.version === 91)),
        )
        .map((r) => ({ ...r, unit })),
    )
    .sort((a, b) => a.at - b.at);
  const due = dues[0];
  const current = grouped.get(id)?.at(-1)?.entry;
  const i = cards.findIndex((c) => c.id === id);
  const repeated = [
    ...new Map(
      (grouped.get(id) ?? []).map((r) => [r.entry.brief, r.entry]),
    ).values(),
  ].filter((e) => e.state === "checked" && e.ratings.includes(0)).length;
  const gap = current?.state === "checked" && current.ratings.includes(0);
  const next =
    current?.state === "checked" && i >= 0 && !gap
      ? cards.slice(i + 1).find((c) => !checked.has(c.id))
      : undefined;
  const unit = due?.unit ?? next?.id ?? (current ? id : first);
  const card = cards.find((c) => c.id === unit);
  return {
    reason: due
      ? "Đến hạn ôn. Làm lại với chất liệu khác."
      : gap
        ? repeated > 1
          ? "Nhiều đề còn tiêu chí ở mức 0. Kiểm lại thao tác nền."
          : "Bạn tự ghi một tiêu chí mức 0. Hãy làm đề khác trước khi đi tiếp."
        : next
          ? "Đã tự kiểm bài trước. Thử bước kế, chưa xác nhận thành thạo."
          : current?.files.some((f) => f.peak === 0)
            ? "Có tệp có đỉnh bằng 0. Kiểm tra đường tín hiệu và xuất lại."
            : current?.help
              ? "Lượt trước đã dùng gợi ý. Thử lại một bước trước khi mở thêm."
              : current
                ? "Mở đúng sổ và bước đã lưu."
                : "Điểm bắt đầu theo mục tiêu bạn chọn. Có thể đổi trong mục lục.",
    checked: checked.size,
    due,
    dues,
    unit,
    card,
    current: grouped.get(unit)?.at(-1)?.entry,
    action: due
      ? "Ôn lại · " + due.label
      : next
        ? "Bài tiếp theo"
        : current
          ? "Tiếp tục"
          : "Mở bài",
  };
}
export function Duration({card}:{card:UnitCard}){
  const d=card.durations;
  return <>{d?.length===3?"Đọc "+d[0]+" phút · Tập "+d[1]+" phút · Tự làm "+d[2]+" phút":card.minutes+" phút"}</>;
}
export function StudyHome({ data }: { data: Library }) {
  const [recent] = useState(last);
  const [cards, setCards] = useState<UnitCard[]>([]);
  const [rows, setRows] = useState<RecordEntry[]>([]);
  const [week, setWeek] = useState<Calendar | null>();
  const [error, fail] = useState(false);
  const [settings, set] = useState(read);
  const [open, ask] = useState(false);
  const [temporary, warn] = useState(false);
  const [loaded, ready] = useState(!recent.book);
  const [attempt, retry] = useState(0);
  useEffect(() => {
    let live = true;
    request<UnitCard[]>("self/index")
      .then((c) => {
        if (!live) return;
        if (!c.length || (recent.book && !c.some((u) => u.id === recent.id))) {
          fail(true);
          return;
        }
        setCards(c);
      })
      .catch(() => {
        if (live) fail(true);
      });
    if (recent.book)
      request<RecordEntry[]>("self/read", "POST", recent.book)
        .then((r) => {
          if (live) {
            setRows(r);
            if (!r.some((x) => x.entry.unit === recent.id)) fail(true);
          }
        })
        .catch(() => {
          if (live) fail(true);
        })
        .finally(() => {
          if (live) ready(true);
        });
    request<Calendar>("calendar?day=")
      .then((w) => {
        if (live) setWeek(w);
      })
      .catch(() => {
        if (live) setWeek(null);
      });
    return () => {
      live = false;
    };
  }, [recent, attempt]);
  if (error || !loaded || !cards.length) {
    return (
      <div className="study10">
        <section className="journey10" aria-label="Tự làm nhạc">
          {error ? (
            <div>
              <p role="alert">
                Chưa đọc được sổ hoặc mục lục trong thư viện này. Kiểm tra kết
                nối với ứng dụng trên máy và tên sổ trước khi học tiếp.
              </p>
              <div className="links10">
                <button
                  onClick={() => {
                    ready(!recent.book);
                    fail(false);
                    setCards([]);
                    setRows([]);
                    retry((n) => n + 1);
                  }}
                >
                  Thử đọc lại
                </button>
                <Link to="/learn/self">Mở mục lục</Link>
              </div>
            </div>
          ) : (
            <p role="status">
              {recent.book
                ? "Đang kiểm tra sổ và bước đã lưu…"
                : "Đang đọc giáo trình…"}
            </p>
          )}
        </section>
      </div>
    );
  }
  function store(values: string[]) {
    set(values);
    ask(false);
    try {
      localStorage.setItem(
        prefs,
        JSON.stringify(values.length ? values : "skip"),
      );
      warn(false);
    } catch {
      warn(true);
    }
  }
  const [experience, daw, style, device, minutes, goal] = settings ?? [];
  const first =
    !experience || experience !== "Đã làm beat"
      ? "Z01.01"
      : goal === "Hoàn thiện demo"
        ? "A01.10"
        : goal === "Làm beat"
          ? "P02.06"
          : "Z01.01";
  const { unit, card, current, action, checked, dues, reason } = studyPlan(
    cards,
    rows,
    recent.id,
    first,
    Date.now(),
  );
  const hint = styleBriefs.find((s) => s[0] === style)?.[1];
  const active = !!recent.book && rows.some((r) => r.entry.unit === recent.id);
  const expected = card?.minutes ?? recent.minutes;
  const target =
    "/learn/self/" +
    unit +
    (style ? "?style=" + encodeURIComponent(style) : "");
  const count = data.lessons.filter((x) => x.steps === 3).length;
  return (
    <div className="study10">
      <div className="journey10">
        <div>
          <small>
            Tiếp tục học · {card?.module ?? "Tự làm nhạc"} · {unit}
            {card && " · Cấp " + card.level}
          </small>
          <h2>{card?.goal ?? (recent.name || "Bắt đầu với FL Studio")}</h2>
          <p>
            {card?.listen ??
              "Mở một dự án trống, kiểm tra đầu ra ở mức nhỏ và tập dừng chủ động."}
          </p>
          <Link
            className={
              "action10" + (active && unit === recent.id ? " continueSelf" : "")
            }
            state={
              active ? { resumeStudy: true, anchor: recent.id } : undefined
            }
            to={target}
          >
            {action} · {unit}
            {active ? " · " + recent.book?.project : ""} →
          </Link>
          <small>
            {!settings?.length && !current && !active
              ? "Lần đầu dùng DAW? Bắt đầu ở đây hoặc chọn lộ trình riêng."
              : reason}
          </small>
          {current && (
            <p>
              {current.product && current.product + " · "}Bước{" "}
              {(current.step ?? 0) + 1}
              {current.help > 0 ? " · Đã dùng gợi ý mức " + current.help : ""}
            </p>
          )}
          <div className="links10">
            {active && unit !== recent.id && (
              <Link
                className="continueSelf"
                to={"/learn/self/" + recent.id}
                state={{ resumeStudy: true }}
              >
                Mở lại · {recent.id}
              </Link>
            )}
            <Link className={!active ? "continueSelf" : ""} to="/learn/self">
              Mục lục 350 bài
            </Link>
            <button aria-expanded={open} onClick={() => ask(!open)}>
              {settings?.length ? "Đổi mục tiêu" : "Chọn lộ trình"}
            </button>
          </div>
        </div>
        <div>
          <b>Buổi học {minutes && "· " + minutes + " phút"}</b>
          <p>
            {card && <><Duration card={card}/><br/></>}
            {expected && Number(minutes) < expected
              ? "Chia nhỏ, làm một bước rồi lưu nháp."
              : dues.length
                ? "Làm đề mới trước khi xem ghi chú cũ."
                : "Nghe, thực hành rồi tự kiểm trên bản riêng."}
          </p>
          <Link to="/progress/calendar">
            {dues.length} lượt ôn tự học đến hạn
          </Link>
          <small>
            350 bài để thực hành, 65 kỹ năng để tra theo mục tiêu. Cùng một lộ trình.<br/>
            {checked}/350 bài tự kiểm · {count}/{data.lessons.length} kỹ năng đủ
            bước
          </small>
          <small>
            {week
              ? "Tuần này · " +
                week.week.reduce((n, d) => n + (d.actual ?? 0), 0) +
                " phút đã ghi"
              : week === null
                ? "Chưa đọc được lịch tuần"
                : "Đang đọc lịch tuần…"}
          </small>
        </div>
      </div>
      {open && (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const values = new FormData(e.currentTarget);
            store(questions.map((_, i) => String(values.get(String(i)))));
          }}
        >
          {questions.map(([label, options], i) => (
            <label key={label}>
              {label}
              <select
                name={String(i)}
                defaultValue={settings?.[i] ?? options[0]}
              >
                {options.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            </label>
          ))}
          <button className="action10">Áp dụng trên máy</button>
          <button type="button" onClick={() => store([])}>
            Bỏ qua
          </button>
        </form>
      )}
      {temporary && <p>Lựa chọn chỉ có hiệu lực ở trang này.</p>}
      {hint && (
        <details open>
          <summary>
            {goal} · {style} · {daw}
          </summary>
          <p>
            {daw !== "FL Studio"
              ? "Dùng phòng nghe trong trình duyệt, tên nút trong bài theo FL Studio. "
              : ""}
            {device === "Chưa có đầu ra"
              ? "Xem đường tín hiệu trước, hoãn phần xác nhận bằng tai."
              : device === "Bàn phím MIDI"
                ? "Thử cùng một nốt với hai lực gõ."
                : "Dùng chuột vẽ nốt, không cần mua bàn phím MIDI."}{" "}
            {hint}
          </p>
          <Link to="/studio/sound">Thử nghe tiếng đầu tiên</Link>
        </details>
      )}
    </div>
  );
}
