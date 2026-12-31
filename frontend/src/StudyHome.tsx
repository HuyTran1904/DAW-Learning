import { nextAction, repeats } from "./practice17";
import { localDay, localDate } from "./studyReview";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { styleBriefs } from "./styleBriefs";
import { request } from "./http";
import type { UnitCard, RecordEntry, Calendar, Library } from "./models";
import {
  studyPlan,
  starts,
  choose,
  situation,
  destination,
  studyMinutes,
  demoGoal,
} from "./studyDecision";
import { last } from "./studyMemory";
import { jobs, selected, bookOf, sameBook } from "./work16";
import type { WorkLog } from "./models";
import "./project16.css";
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
export { studyPlan } from "./studyDecision";
export function Duration({ card }: { card: UnitCard }) {
  const d = card.durations;
  return (
    <>
      {d?.length === 3
        ? "Đọc " +
          d[0] +
          " phút · Tập " +
          d[1] +
          " phút · Tự làm " +
          d[2] +
          " phút"
        : card.minutes + " phút"}
    </>
  );
}
export function PracticeReasons({ work }: { work?: WorkLog }) {
  const memory = work?.practice;
  if (!memory || memory.hidden || memory.reasons.length !== 2) return null;
  return (
    <details className="heroReviewNote">
      <summary>Vì sao có gợi ý này?</summary>
      <p>{memory.transfer}</p>
      {memory.reasons.map((reason) => (
        <p key={reason}>{reason}</p>
      ))}
      <small>
        Hai lượt tự ghi trong sổ này. Có thể ẩn gợi ý ở bước Làm lại.
      </small>
    </details>
  );
}
export function StudyHome({ data, compact = false }: { data: Library; compact?: boolean }) {
  const [material, pick] = useState(situation);
  const [project] = useState(() => selected());
  const [work, setWork] = useState<WorkLog>();
  const [recent] = useState<ReturnType<typeof last>>(() => {
    const saved = last();
    if (!project || sameBook(saved.book, project)) return saved;
    return { book: bookOf(project), id: "", name: "" };
  });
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
        if (!c.length || (recent.id && !c.some((u) => u.id === recent.id))) {
          fail(true);
          return;
        }
        setCards(c);
      })
      .catch(() => {
        if (live) fail(true);
      });
    if (project)
      request<WorkLog>("projects16/read", "POST", project)
        .then((w) => {
          if (!live) return;
          if (w.versions.length) setWork(w);
          else fail(true);
        })
        .catch(() => {
          if (live) fail(true);
        });
    if (recent.book)
      request<RecordEntry[]>("self/read", "POST", recent.book)
        .then((r) => {
          if (live) {
            setRows(r);
            if (recent.id && !r.some((x) => x.entry.unit === recent.id))
              fail(true);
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
  }, [recent, attempt, project]);
  if (error || !loaded || !cards.length || (project && !work)) {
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
                {project && (
                  <Link to={jobs[project.kind].url}>Kiểm tra tên sổ dự án</Link>
                )}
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
    const to = destination(values, "");
    const selected = values.length
      ? (Object.keys(starts).find((k) => starts[k] === to) ?? demoGoal)
      : "";
    set(values);
    pick(selected);
    choose(selected);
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
  const [, daw, style, device, minutes, goal] = settings ?? [];
  const first = destination(settings ?? [], material);
  const route = first.startsWith("/") || !first;
  const explicit = !!material || (!!settings?.length && !rows.length && !work);
  const {
    unit,
    card,
    current,
    action,
    checked,
    dues,
    reason,
    due,
    draft,
    focusProject,
  } = studyPlan(cards, rows, recent.id, first, Date.now(), explicit, !!work);
  const alternate = route && unit === first;
  const special = !first
    ? "Hoàn thiện demo · Bạn có gì rồi?"
    : first === "/learn/try"
      ? "Thử làm nhạc ngay"
      : "Luyện tai riêng";
  const back = draft?.unit ?? recent.id;
  const hint = styleBriefs.find((s) => s[0] === style)?.[1];
  const active = !!recent.book && !!rows.length;
  const version = work?.versions.at(-1);
  const job = work && jobs[work.key.kind];
  const focus = job && version && focusProject;
  const review =
    work && repeats(work).find((t) => t.at >= Date.now() - 86400000);
  const resume = {
    resumeStudy: true,
    book: recent.book,
    fromWork: project?.kind,
    anchor: recent.id,
  };
  const expected = card ? studyMinutes(card) : recent.minutes;
  const target = alternate
    ? first || "/learn/self?start=demo"
    : "/learn/self/" +
      unit +
      (style ? "?style=" + encodeURIComponent(style) : "");
  const count = data.lessons.filter((x) => x.steps === 3).length;
  if (compact) return (
    <div className="study10 studyRouteStrip">
      <label>
        <span className="srOnly">Bạn đang có gì hoặc muốn tập gì?</span>
        <select value={material} onChange={(e) => {
          pick(e.target.value);
          warn(!choose(e.target.value));
        }}>
          <option value="">Theo sổ và lịch ôn</option>
          {material === demoGoal && <option>{demoGoal}</option>}
          {Object.keys(starts).map((k) => <option key={k}>{k}</option>)}
        </select>
      </label>
      <Link className="action10" to={focus ? job.url : target}
        state={focus ? { workKey: project, workCoach: work?.practice?.resume } : resume}>
        {focus ? "Tiếp tục · " + job.name : alternate ? special : action + " · " + unit}
      </Link>
      {unit === "A01.10" && <><Link to="/learn/self/A01.01">A01.01</Link><Link to="/learn/self/A01.02">A01.02</Link></>}
      {current && !focus && <span>Bước {(current.step ?? 0) + 1}</span>}
      {active && back && unit !== back && <Link to={"/learn/self/"+back} state={resume} onClick={()=>choose("")}>Mở lại · {back}</Link>}
      {due && <Link to={"/learn/self/"+due.unit} state={resume} onClick={()=>choose("")}>Chuyển sang ôn · {due.unit} · {due.label}</Link>}
      <Link to="/learn/foundation">Nền tảng</Link>
      <Link to="/learn/foundation/practice">Tự luyện</Link>
      <Link to="/learn/foundation/piece">Bản 16 ô</Link>
      {temporary && <span role="status">Chỉ lưu trong phiên</span>}
    </div>
  );
  return (
    <div className="study10">
      <div className="journey10">
        <div>
          {focus ? (
            <>
              <small>
                Sản phẩm đang làm · {project?.profile} / {project?.project} ·
                bản {version.revision}
              </small>
              <h2>
                {job.name} · {job.steps[version.data.stage]}
              </h2>
              <p>
                Đây là bước bạn đã lưu trong dự án.{" "}
                {work?.practice?.resume
                  ? work.practice.status + " · mở lại đúng bước đã lưu."
                  : work && nextAction(version.data, work.key.kind)}
              </p>
              <Link
                className="action10"
                state={{ workKey: project, workCoach: work?.practice?.resume }}
                to={job.url}
              >
                {work?.practice?.resume
                  ? "Tiếp tục nháp Coach →"
                  : "Tiếp tục dự án →"}
              </Link>
              {project &&
                !work?.practice?.resume &&
                ["beat", "demo", "brief"].includes(project.kind) && (
                  <Link
                    state={{ workKey: project, workCoach: true }}
                    to={job.url}
                  >
                    Mở Coach tại bước này
                  </Link>
                )}
              <PracticeReasons work={work} />
              {review && work?.practice && (
                <small>
                  <Link to={"/progress/calendar?day=" + localDay(review.at)}>
                    Ôn sau {review.label} · {localDate(review.at)}
                  </Link>
                </small>
              )}
            </>
          ) : (
            <>
              <small>
                {active || work
                  ? "Sổ " + recent.book?.profile + " · " + recent.book?.project
                  : "Chưa có sản phẩm · Lưu nháp để bắt đầu"}{" "}
                · {card?.module ?? "Tự làm nhạc"} {card && unit}
                {card && " · Cấp " + card.level}
              </small>
              <h2>
                {alternate
                  ? special
                  : (card?.goal ?? (recent.name || "Bắt đầu với FL Studio"))}
              </h2>
              <p>
                {alternate
                  ? !first
                    ? "Chọn vòng lặp, bố cục hoặc bản thu để đi tiếp."
                    : "Thử nghe ở mức nhỏ và dừng để so sánh."
                  : (card?.listen ??
                    "Mở một dự án trống, kiểm tra đầu ra ở mức nhỏ và tập dừng chủ động.")}
              </p>
              <Link
                className={
                  "action10" +
                  (active && unit === recent.id ? " continueSelf" : "")
                }
                state={active || project ? resume : undefined}
                onClick={() => {
                  if (!alternate) choose("");
                }}
                to={target}
              >
                {alternate ? special : action + " · " + unit}
                {active ? " · " + recent.book?.project : ""} →
              </Link>
              <small>
                {!explicit && !current && !active
                  ? "Lần đầu dùng DAW? Bắt đầu ở đây hoặc chọn lộ trình riêng."
                  : reason}
              </small>
              {current && (
                <p>
                  {current.product && current.product + " · "}Bước{" "}
                  {(current.step ?? 0) + 1}
                  {current.help > 0
                    ? " · Đã dùng gợi ý mức " + current.help
                    : ""}
                </p>
              )}
            </>
          )}
          {!open && (
            <label>
              Bạn đang có gì hoặc muốn tập gì?{" "}
              <select
                value={material}
                onChange={(e) => {
                  pick(e.target.value);
                  warn(!choose(e.target.value));
                }}
              >
                <option value="">Theo sổ và lịch ôn</option>
                {material === demoGoal && <option>{demoGoal}</option>}
                {Object.keys(starts).map((k) => (
                  <option key={k}>{k}</option>
                ))}
              </select>
            </label>
          )}
          {unit === "A01.10" && (
            <p>
              Bài nền gợi ý · <Link to="/learn/self/A01.01">A01.01</Link> ·{" "}
              <Link to="/learn/self/A01.02">A01.02</Link>
            </p>
          )}
          <div className="links10">
            {job && !focus && (
              <Link
                state={{ workKey: project }}
                to={job.url}
                onClick={() => choose("")}
              >
                Về dự án · {project?.project}
              </Link>
            )}
            {active && back && unit !== back && (
              <Link
                className="continueSelf"
                to={"/learn/self/" + back}
                state={resume}
                onClick={() => choose("")}
              >
                Mở lại · {back}
              </Link>
            )}
            <Link
              className={!active ? "continueSelf" : ""}
              state={recent.book ? resume : undefined}
              to="/learn/self"
            >
              Mục lục 350 bài
            </Link>
            <button aria-expanded={open} onClick={() => ask(!open)}>
              {settings?.length ? "Đổi mục tiêu" : "Chọn lộ trình"}
            </button>
          </div>
        </div>
        <div>
          <b>
            Buổi học ·{" "}
            {minutes || (focus ? 15 : card ? studyMinutes(card) : 10)} phút
          </b>
          <p>
            {card && !focus && (
              <>
                <Duration card={card} />
                <br />
              </>
            )}
            {focus
              ? "Dành buổi này cho một bước. Lưu lại trước khi dừng."
              : expected && Number(minutes) < expected
                ? "Đọc mục tiêu, nghe một mốc rồi lưu nháp. Tổng bài dài hơn quỹ giờ."
                : dues.length
                  ? "Làm đề mới trước khi xem ghi chú cũ."
                  : "Nghe, thực hành rồi tự kiểm trên bản riêng."}
          </p>
          <Link to="/progress/calendar">
            {dues.length} lượt ôn tự học đến hạn
          </Link>
          {due && (
            <Link
              state={resume}
              onClick={() => choose("")}
              to={"/learn/self/" + due.unit}
            >
              Chuyển sang ôn · {due.unit} · {due.label}
            </Link>
          )}
          <small>
            350 bài để thực hành, 65 kỹ năng để tra theo mục tiêu. Cùng một lộ
            trình.
            <br />
            Bài đã tự kiểm trong sổ · {checked}/350
            <br />
            Hồ sơ · {count}/{data.lessons.length} kỹ năng đủ bước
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
      <div className="workLinks">
        {target !== "/learn/try" && (
          <Link to="/learn/try">Thử làm nhạc ngay</Link>
        )}
        <Link to="/learn/demo">Demo 60–90 giây</Link>
        <Link to="/learn/brief">Phối cho ca sĩ · Mô phỏng</Link>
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
          <button>Áp dụng trên máy</button>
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
