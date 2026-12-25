import { useEffect, useRef, useState } from "react";
import { Link, useParams, useBlocker } from "react-router-dom";
import type {
  Lesson as Skill,
  Notebook,
  RecordEntry,
  StudyLog,
  Unit,
  UnitCard,
  DeepLesson,
  WaveProof,
} from "./models";
import { request } from "./http";
import "./selfstudy.css";
import { ListeningTools } from "./ListeningTools";
import { ManifestCheck } from "./ManifestCheck";
import { BlindEvidence } from "./BlindEvidence";
import { LevelMeasurements } from "./LevelMeasurements";
import { SpectrumMeasurements } from "./SpectrumMeasurements";
import { KeyMeasurements } from "./KeyMeasurements";
import { Teaching, Evidence, Review91, task } from "./DeepStudy";
import {
  localDate,
  localDay,
  reviewDates,
  searchText,
  symptoms,
} from "./studyReview";
import { gear, styleBriefs } from "./styleBriefs";
import {
  missingWork,
  nextStudy,
  WorkForm,
  StudyProgress,
} from "./StudyPortfolio";

const root = "/learn/self";
const modes = [
  "",
  "Nhận biết",
  "Làm theo",
  "Biến đổi",
  "Sửa lỗi",
  "Tự sáng tạo",
];
const phases = {
  read: "Đã xem",
  draft: "Đang luyện",
  submitted: "Đã nộp",
  checked: "Đã tự kiểm",
  skipped: "Bỏ qua",
};
const scales = [
  [
    "Kỹ thuật",
    "Chưa lặp được thao tác",
    "Làm được theo hướng dẫn",
    "Tự mở lại và tái hiện",
    "Tái hiện khi đổi thiết lập",
  ],
  [
    "Nghe",
    "Chưa định vị được",
    "Nghe sau khi được chỉ mốc",
    "Chỉ đúng mốc và mô tả",
    "Kiểm lại trong toàn bài khác",
  ],
  [
    "Quyết định",
    "Chưa chọn",
    "Chọn theo mẫu",
    "Chọn theo mục tiêu nghe",
    "Bảo vệ đánh đổi trước ràng buộc mới",
  ],
  [
    "Tự sửa",
    "Chưa tìm ra vấn đề",
    "Sửa theo chỉ dẫn và chỉ ra chỗ sửa",
    "Tự thử và đối chiếu cùng mốc",
    "Đề mới, loại giả thuyết khác và kiểm tác dụng phụ",
  ],
  [
    "Giải thích",
    "Chưa có lý do",
    "Nêu thao tác",
    "Nối thao tác với điều nghe thấy",
    "Giải thích cả trường hợp ngoại lệ",
  ],
  [
    "Vận dụng",
    "Thử lại chưa được",
    "Đổi điều kiện có trợ giúp",
    "Tự áp dụng vào đoạn khác",
    "Tự hoàn tất đề khác và kiểm lại",
  ],
];
const remember = "self.pc.1";
function last(): {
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
export function CalendarStudy({ day }: { day: string }) {
  const [rows, load] = useState<RecordEntry[]>([]);
  const [failed, fail] = useState(false);
  const [book] = useState(() => last().book);
  useEffect(() => {
    if (!book) return;
    let live = true;
    request<RecordEntry[]>("self/read", "POST", book)
      .then((data) => {
        if (live) load(data);
      })
      .catch(() => {
        if (live) fail(true);
      });
    return () => {
      live = false;
    };
  }, [book]);
  const due = rows
    .filter((r) => r.entry.state === "checked" && r.entry.brief === 1)
    .filter(
      (r, i, list) =>
        list.findIndex((x) => x.entry.unit === r.entry.unit) === i,
    )
    .flatMap((r) =>
      reviewDates(rows.filter((x) => x.entry.unit === r.entry.unit))
        .filter(
          (t) =>
            !t.done &&
            localDay(t.at) <= day &&
            (t.challenge !== "week" ||
              rows.some(
                (x) => x.entry.unit === r.entry.unit && x.entry.version === 91,
              )),
        )
        .map((t) => ({ ...r, ...t })),
    );
  return (
    <details>
      <summary>Tự làm nhạc · {due.length} bài ôn đến ngày này</summary>
      {failed && <p>Chưa đọc được sổ gần nhất.</p>}
      {book && (
        <p>
          {book.profile} / {book.project} · lịch UTC+7 · tự kiểm
        </p>
      )}
      {due.map((r) => (
        <p key={r.entry.unit + r.challenge}>
          <Link to={root + "/" + r.entry.unit}>
            Làm đề mới · {r.entry.unit} · {r.label}
          </Link>{" "}
          · từ {localDate(r.at)}
        </p>
      ))}
      <Link to={root}>Mở sổ và chọn bài khác</Link>
    </details>
  );
}
export function ResumeStudy() {
  const { id, name, book, minutes, step, product } = last();
  return (
    <Link className="continueSelf" to={id ? root + "/" + id : root}>
      Tự làm nhạc{" "}
      <span>
        {name
          ? "Tiếp tục · " +
            name +
            (book ? " · " + book.project : "") +
            (typeof product === "string" && product ? " · " + product : "") +
            (typeof step === "number" ? " · bước " + (step + 1) : "") +
            (typeof minutes === "number"
              ? " · " + minutes + " phút dự kiến"
              : "")
          : "Bắt đầu với FL Studio"}{" "}
        →
      </span>
    </Link>
  );
}
export function SelfStudy({ skills }: { skills: Skill[] }) {
  const { id } = useParams();
  const [units, load] = useState<UnitCard[]>([]);
  const [problem, fail] = useState("");
  const [rows, set] = useState<RecordEntry[]>([]);
  const [book, open] = useState<Notebook>();
  const [form, edit] = useState<Notebook>(
    () => last().book || { profile: "", project: "" },
  );
  const [busy, wait] = useState(false);
  useEffect(() => {
    request<UnitCard[]>("self/index")
      .then(load)
      .catch(() => fail("Chưa mở được giáo trình. Thử tải lại."));
  }, []);
  async function resume() {
    wait(true);
    fail("");
    try {
      set(await request<RecordEntry[]>("self/read", "POST", form));
      open(form);
    } catch {
      fail("Chưa mở được sổ. Kiểm kết nối và tên hồ sơ.");
    } finally {
      wait(false);
    }
  }
  const u = units.find((t) => t.id === id || t.legacy.includes(id || ""));
  const [detail, show] = useState<{ unit: Unit; course?: DeepLesson }>();
  useEffect(() => {
    if (!u) return;
    let live = true;
    fail("");
    Promise.all([
      request<Unit>("self/unit/" + u.id),
      u.version === 91 ? request<DeepLesson>("self/lesson/" + u.id) : undefined,
    ])
      .then(([unit, course]) => {
        if (
          unit.id !== u.id ||
          unit.version !== u.version ||
          (course && (course.id !== unit.id || course.version !== unit.version))
        )
          throw Error();
        if (live) show({ unit, course });
      })
      .catch(() => {
        if (live)
          fail("Không tải được bài. Hãy tải lại để kiểm tra phiên bản.");
      });
    return () => {
      live = false;
    };
  }, [u]);
  const formNode = !book && (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        void resume();
      }}
    >
      <label>
        Hồ sơ làm nhạc
        <input
          required
          maxLength={48}
          value={form.profile}
          onChange={(e) => edit({ ...form, profile: e.target.value })}
        />
      </label>
      <label>
        Tên dự án
        <input
          required
          maxLength={60}
          value={form.project}
          onChange={(e) => edit({ ...form, project: e.target.value })}
        />
      </label>
      <button disabled={busy || !form.profile.trim() || !form.project.trim()}>
        Mở sổ trên máy
      </button>
      <small>
        Lưu trên máy khi bạn chọn lưu. Trình duyệt nhớ tên sổ và bài gần nhất.
      </small>
    </form>
  );
  return (
    <div className="self">
      <div className="snav">
        <Link to={root}>Tự làm nhạc</Link> · FL Studio trên Windows · Ngoại
        tuyến
        {book && (
          <span>
            {book.profile} / {book.project}{" "}
            <button
              onClick={() => {
                open(undefined);
                set([]);
              }}
              disabled={!!id}
            >
              Đổi sổ ở mục lục
            </button>
          </span>
        )}
      </div>
      {problem && <p role="alert">{problem}</p>}
      {!id && formNode}
      {!units.length ? null : !id ? (
        <Index units={units} rows={rows} />
      ) : u && detail?.unit.id !== u.id ? (
        <p>Đang mở học liệu…</p>
      ) : u && detail ? (
        <Lesson
          key={u.id + JSON.stringify(book)}
          u={detail.unit}
          course={detail.course}
          {...{ rows, set, book, formNode, skills }}
          next={units.find((x) => x.prior === u.id)}
        />
      ) : (
        <p>
          Chưa có bài này. <Link to={root}>Mở mục lục</Link>
        </p>
      )}
    </div>
  );
}
const diagnoses = [
  [
    "Từ dự án trống, phát và mở lại một WAV của bạn. Vướng ở đường tiếng hay bản xuất?",
    "Z01.08",
    "Z02.09",
  ],
  [
    "Làm vòng mới, gõ qua hai vòng rồi nghe mono. Vướng ở nhịp hay cân bằng?",
    "F01.01",
    "F05.05",
  ],
  [
    "Biến một loop thành demo có kết. Cú trống bị chìm hay đoạn sau chưa khác?",
    "P02.06",
    "P06.04",
  ],
  [
    "Nghe lại bản hoàn chỉnh sau khi nghỉ. Lời bị che hay đuôi bài bị cắt?",
    "I05.07",
    "I08.06",
  ],
  [
    "Đổi màu đệm cho một lead rồi kiểm ở loa khác. Vướng ở hòa âm hay khả năng chuyển hệ?",
    "A01.10",
    "A07.06",
  ],
  [
    "Tự thử giao lại một EP khi đổi yêu cầu. Khó diễn giải phản hồi hay đóng gói?",
    "R03.01",
    "R04.10",
  ],
];
function Index({ units, rows }: { units: UnitCard[]; rows: RecordEntry[] }) {
  const [q, find] = useState(""),
    [time, limit] = useState(180);
  const recent = rows.at(-1);
  const [kit, choose] = useState(""),
    [style, pick] = useState("");
  const filtered = units.filter(
    (t) =>
      (!kit || (kit === "basic" ? !gear(t.id) : gear(t.id).includes(kit))) &&
      (!style || ["P01.01", "A08.02", "A08.10"].includes(t.id)) &&
      t.minutes <= time &&
      searchText(
        [t.id, t.goal, t.module, t.listen, symptoms[t.id], ...t.legacy].join(
          " ",
        ),
      ).includes(searchText(q)),
  );
  return (
    <>
      <h1>Bạn muốn làm gì hôm nay?</h1>
      <div className="starts">
        <Link to={root + "/Z01.08"}>Tôi chưa từng dùng DAW</Link>
        <Link to={root + "/P02.06"}>Tôi đã biết làm beat</Link>
        <Link to={root + "/A01.10"}>Tôi muốn hoàn thiện bài đang làm</Link>
      </div>
      <p>
        Muốn học tuần tự?{" "}
        <Link to={root + "/Z01.01"}>Bắt đầu từ thiết bị và mức nghe</Link> ·{" "}
        <Link to={root + "/I08.01"}>Chốt một bài đang dở</Link>
      </p>
      {recent && (
        <p>
          <Link to={root + "/" + recent.entry.unit}>
            Tiếp tục {recent.entry.unit} · {phases[recent.entry.state]}
          </Link>
        </p>
      )}
      <details>
        <summary>Kiểm tra trình độ</summary>
        {diagnoses.map(([task, ...ids], i) => (
          <p key={task}>
            Cấp {i} · {task}{" "}
            {ids.map((k) => (
              <Link key={k} to={root + "/" + k}>
                {units.find((t) => t.id === k)?.goal}{" "}
              </Link>
            ))}
          </p>
        ))}
        Chọn nơi bạn vướng, không cần hoàn thành bài trước. Tự khai không cấp
        chứng nhận.
      </details>
      <div className="snav">
        <label>
          Tìm theo mục tiêu
          <input value={q} onChange={(e) => find(e.target.value)} />
        </label>
        <label>
          Thể loại
          <select value={style} onChange={(ev) => pick(ev.target.value)}>
            <option value="">Mọi phong cách</option>
            {styleBriefs.map(([name]) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label>
          Thiết bị và điều kiện
          <select value={kit} onChange={(ev) => choose(ev.target.value)}>
            <option value="">Tất cả</option>
            <option value="basic">Bộ cơ bản</option>
            {["Phím đàn", "Mic", "giọng", "Hệ nghe", "cộng tác"].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Thời gian tối đa
          <select value={time} onChange={(e) => limit(Number(e.target.value))}>
            {[15, 25, 45, 90, 180].map((n) => (
              <option key={n} value={n}>
                {n} phút
              </option>
            ))}
          </select>
        </label>
      </div>
      <StudyProgress rows={rows} />
      {rows.length > 0 && (
        <details>
          <summary>Theo sản phẩm trong dự án này · tự khai</summary>
          {Array.from(
            new Set(rows.map((r) => r.entry.product.trim()).filter(Boolean)),
          ).map((name) => (
            <details key={name}>
              <summary>{name}</summary>
              {rows
                .filter((r) => r.entry.product.trim() === name)
                .map(({ entry: v, revision }) => (
                  <p key={v.unit + revision}>
                    <Link to={root + "/" + v.unit}>
                      {v.unit} · bản {revision}
                    </Link>{" "}
                    · {phases[v.state]} · {v.reason || "Còn thiếu quyết định"} ·{" "}
                    {v.result || "Kiểm lại sau sửa"}
                  </p>
                ))}
            </details>
          ))}
        </details>
      )}
      {style && (
        <p>
          Ba đề theo phong cách · nghe, đổi cách phối và tự làm. Dùng nhạc của
          bạn hoặc nguồn được phép.
        </p>
      )}
      {!filtered.length && <p>Không có bài khớp. Thử bỏ một điều kiện lọc.</p>}
      {Array.from(new Set(filtered.map((t) => t.module))).map((m) => {
        const list = filtered.filter((t) => t.module === m);
        return (
          <details key={m} open={!!q || !!style}>
            <summary>
              Cấp {list[0].level} · {m} ({list.length})
            </summary>
            {list.map((t) => {
              const r = rows.filter((r) => r.entry.unit === t.id).at(-1);
              return (
                <p key={t.id}>
                  <Link
                    to={
                      root +
                      "/" +
                      t.id +
                      (style ? "?style=" + encodeURIComponent(style) : "")
                    }
                  >
                    {t.id} · {t.goal}
                  </Link>{" "}
                  · {t.version === 91 ? "9.1 · đọc và tập " : ""}
                  {t.minutes} phút · {modes[t.mode]}{" "}
                  {r && phases[r.entry.state]}
                </p>
              );
            })}
          </details>
        );
      })}
      <details>
        <summary>Hồ sơ tự kiểm · {rows.length} bản lưu</summary>
        {rows
          .slice()
          .reverse()
          .map((r) => (
            <History key={r.entry.unit + r.revision} row={r} />
          ))}
      </details>
      <div className="snav">
        <Link to="/progress/calendar">Lịch học và ôn</Link>
        <Link to="/learn/song">Làm bài nhạc đầu tiên</Link>
        <Link to="/learn">Cây kỹ năng</Link>
        <Link to="/practice/ear">Luyện tai</Link>
        <Link to="/studio/compare">So sánh mù</Link>
        <Link to="/studio/portfolio">Portfolio</Link>
      </div>
    </>
  );
}
const participationLabels = {
  solo: "Tự thực hiện · không có người khác",
  scenario: "Mô phỏng · chưa có phản hồi thực",
  collaboration: "Có người tham gia · tự khai, chưa xác minh",
};

function History({ row: r }: { row: RecordEntry }) {
  const e = r.entry;
  return (
    <details>
      <summary>
        {e.unit} · {e.product} · {phases[e.state]} · đề {e.brief} · v
        {r.revision}
      </summary>
      {new Date(r.saved).toLocaleString("vi")} · Hỗ trợ {e.help}/3 ·{" "}
      {e.independent ? "Tự khai làm lại độc lập" : "Luyện tập"}
      <p>
        {e.style} {e.observation} ·{" "}
        {e.ratings
          .map(
            (n, i) =>
              scales[i]?.[0] +
              " " +
              (n === -1 ? "chưa rõ" : n === -2 ? "không áp dụng" : n),
          )
          .join(" / ")}
      </p>
      {e.participant && (
        <p>Hình thức tham gia · {participationLabels[e.participant]}</p>
      )}
      {e.works?.map((w, i) => (
        <p key={i}>
          {w.code} {w.name} · {w.location} {w.delivery} · {w.origin} · {w.first}{" "}
          → {w.final} ·{" "}
          {w.source === "listener"
            ? "Người nghe tự khai"
            : w.source === "scenario"
              ? "Mô phỏng"
              : "Tự nghe"}{" "}
          · {w.response} · {w.receipt}
          {w.approach_a && <> · Hướng A · {w.approach_a}</>}
          {w.approach_b && <> · Hướng B · {w.approach_b}</>}
        </p>
      ))}
      <p>
        Phiên bản đề và tiêu chí · {e.version === 91 ? "9.1" : "1"} ·{" "}
        {e.challenge === "week"
          ? "Một tuần"
          : e.challenge === "recall"
            ? "48 giờ"
            : "Luyện"}
      </p>
      {e.answers?.map((a) => (
        <p key={a.prompt}>
          {a.prompt} · {a.value}
        </p>
      ))}
      {e.handover}
      <p>
        {e.context} {e.marker} {e.choice} {e.reason} {e.result} {e.confidence}{" "}
        {e.feedback}
      </p>
      {e.files.map((f) => (
        <p key={f.slot}>
          {f.slot} · {f.seconds.toFixed(2)} s · {f.rate} Hz ·{" "}
          {f.digest.slice(0, 10)} <WaveFormat proof={f} />
        </p>
      ))}
      {e.timing}
    </details>
  );
}
function fresh(u: Unit, brief: number): StudyLog {
  return {
    unit: u.id,
    version: u.version,
    route: u.level >= 3 || brief > 1 ? "solo" : "learn",
    challenge: brief === 1 ? "main" : "practice",
    brief,
    help: 0,
    state: "read",
    marker: "",
    choice: "",
    reason: "",
    result: "",
    confidence: "",
    product: "",
    files: [],
    ratings: scales.map(() => -1),
    context: "",
    feedback: "",
    timing: "",
    independent: false,
  };
}
type Props = {
  skills: Skill[];
  formNode: React.ReactNode;
  u: Unit;
  book?: Notebook;
  rows: RecordEntry[];
  set: (r: RecordEntry[]) => void;
  course?: DeepLesson;
  next?: UnitCard;
};
function Lesson({ course, skills, formNode, u, book, rows, set, next }: Props) {
  const history = rows.filter((r) => r.entry.unit === u.id),
    previous = history.at(-1);
  const asked = new URLSearchParams(location.search).get("style");
  const chosen = styleBriefs.find(([s]) => s === asked)?.[0] || "";
  const [e, edit] = useState<StudyLog>(
    () => previous?.entry || { ...fresh(u, 1), style: chosen },
  );
  const d = e.version === 91 ? course : undefined;
  const objective = e.version === 1 ? (u.legacy_listen ?? u.listen) : u.listen;
  const mode = e.version === 1 ? (u.legacy_mode ?? u.mode) : u.mode;
  const style = styleBriefs.find(([s]) => s === e.style);
  const kind = ["P01.01", "A08.02", "A08.10"].indexOf(u.id);
  const [mediaVersion, resetMedia] = useState(0);
  const [dirty, change] = useState(false),
    [busy, wait] = useState(false),
    [msg, say] = useState("");
  const seen = e.observation || "";
  const blocker = useBlocker(dirty || busy);
  useEffect(() => {
    if (!dirty && !busy) return;
    const warn = (ev: BeforeUnloadEvent) => ev.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty, busy]);
  const a = u.id === "Z01.08",
    b = u.id === "P02.06",
    c = d ? d.media === "revision" : u.id === "A01.10",
    transfer = e.brief > 1;
  const submitted = history.some(
    (x) =>
      x.entry.brief === 1 &&
      x.entry.state === "submitted" &&
      (!c ||
        ["A", "B"].every(
          (slot) =>
            x.entry.files.find((f) => f.slot === slot)?.digest ===
            e.files.find((f) => f.slot === slot)?.digest,
        )),
  );
  function patch(part: Partial<StudyLog>) {
    edit({ ...e, ...part });
    change(true);
    say("");
  }
  async function revealHint() {
    if (!book) return;
    wait(true);
    try {
      // Only commit assistance and previously saved data. Never save unsubmitted notes automatically.
      const base =
        previous?.entry.brief === e.brief ? previous.entry : fresh(u, e.brief);
      const entry = {
        ...base,
        challenge: e.challenge,
        route: e.route,
        step: e.step,
        state: "draft",
        help: e.help + 1,
        independent: false,
      };
      set(
        await request<RecordEntry[]>("self/save", "PUT", {
          ...book,
          parent: previous?.revision || 0,
          entry,
        }),
      );
      patch({ help: entry.help, independent: false });
      try {
        localStorage.setItem(
          remember,
          JSON.stringify({
            book,
            id: u.id,
            name: u.goal,
            product: entry.product,
            step: d ? (entry.step ?? 0) : undefined,
            minutes: d && entry.route === "solo" ? d.minutes[2] : u.minutes,
          }),
        );
      } catch {
        say("Đã lưu mức hỗ trợ vào sổ. Trình duyệt không nhớ bài gần nhất.");
      }
    } catch {
      say("Chưa ghi được mức hỗ trợ. Kiểm sổ và kết nối rồi thử lại.");
    } finally {
      wait(false);
    }
  }
  async function save(state: StudyLog["state"]) {
    if (!book) return;
    const entry = {
      ...e,
      state,
      independent: state === "checked" && e.independent && transfer && !e.help,
    };
    wait(true);
    try {
      const updated = await request<RecordEntry[]>("self/save", "PUT", {
        ...book,
        parent: previous?.revision || 0,
        entry,
      });
      set(updated);
      change(false);
      edit(entry);
      say(phases[state] + " · đã lưu trên máy");
      try {
        localStorage.setItem(
          remember,
          JSON.stringify({
            book,
            id: u.id,
            name: u.goal,
            product: entry.product,
            step: d ? (entry.step ?? 0) : undefined,
            minutes: d && entry.route === "solo" ? d.minutes[2] : u.minutes,
          }),
        );
      } catch {
        say("Đã lưu vào sổ. Trình duyệt không nhớ điểm tiếp tục.");
      }
    } catch (err) {
      say(
        err instanceof Error && err.message === "conflict"
          ? "Sổ đã thay đổi. Sao chép ghi chú trước khi mở lại."
          : "Chưa lưu. Kiểm kết nối, tệp và nội dung. Đề độc lập cần sản phẩm mới, không dùng lại WAV cũ.",
      );
    } finally {
      wait(false);
    }
  }
  const due = history.find(
    (r) => r.entry.brief === 1 && r.entry.state === "checked",
  );
  const text = (
    key: "reason" | "marker" | "product" | "result" | "context" | "feedback",
    label: string,
  ) => (
    <label>
      {label}
      <textarea
        rows={key === "product" ? 1 : 2}
        value={e[key]}
        maxLength={
          key === "product"
            ? 160
            : key === "marker"
              ? 400
              : key === "context"
                ? 500
                : 1200
        }
        onChange={(ev) => patch({ [key]: ev.target.value })}
      />
    </label>
  );
  const need = d ? d.required : a ? ["A"] : b || c ? ["A", "B"] : [],
    has = need.every((k) => e.files.some((f) => f.slot === k && f.peak > 0));
  const incomplete = d?.evidence.find((_, i) => !e.answers?.[i]?.value.trim());
  const mismatched =
    d &&
    ["pair", "triple", "revision"].includes(d.media) &&
    differentLengths(e.files);
  const wrongChannels =
    d?.measure === "stereo" && e.files.some((f) => f.channels !== 2);
  const ready = !!(
    (!d?.participation || e.participant) &&
    !wrongChannels &&
    has &&
    e.marker.trim() &&
    e.product.trim() &&
    !incomplete &&
    !mismatched
  );
  const ratingMissing = d
    ? d.criteria.some((c) => e.ratings[c.axis] === -1) ||
      d.criteria.every((c) => e.ratings[c.axis] < 0)
    : e.ratings.includes(-1);
  const missing =
    (d?.participation && !e.participant
      ? "Chọn hình thức tham gia của lượt này."
      : "") ||
    (wrongChannels
      ? "Chọn WAV stereo hai kênh để so Mid và Side. Có thể lưu nháp."
      : mismatched
        ? "Độ dài lệch trên 50 ms. Xuất lại đúng cùng vùng."
        : incomplete
          ? "Cần ghi · " + incomplete
          : "") ||
    missingWork(e, submitted) ||
    (!ready
      ? (d ? "Ghi quan sát và tên sản phẩm" : "Ghi mốc và tên sản phẩm") +
        (has ? "." : " rồi chọn WAV có tín hiệu " + need.join(", ") + ".")
      : c &&
          !transfer &&
          (!submitted ||
            !e.feedback.trim() ||
            !e.files.some((f) => f.slot === "C" && f.peak))
        ? "Nộp A/B trước, xử lý phản hồi rồi thêm WAV C."
        : !e.choice || !e.reason.trim() || !e.result.trim() || !e.confidence
          ? "Ghi quyết định, lý do, cách tự sửa và độ chắc chắn."
          : ratingMissing
            ? "Tự đối chiếu các tiêu chí. Có thể lưu nháp khi chưa đủ dữ liệu."
            : "");
  return (
    <>
      <div className="snav">
        {u.id} · {u.module} · {d ? "Đọc và tập " : ""}
        {u.minutes} phút · {transfer ? "Đề vận dụng" : modes[mode]}{" "}
        {skills
          .filter((s) => u.legacy.includes(s.id))
          .map((s) => (
            <Link key={s.id} to={"/learn/" + s.id}>
              Kỹ năng · {s.title} ·{" "}
              {s.confirmed
                ? "Đã xác nhận trong thư viện cũ"
                : s.steps + "/3 bước cũ"}
            </Link>
          ))}{" "}
        {u.prior && <Link to={root + "/" + u.prior}>Bài trước {u.prior}</Link>}
      </div>
      <h1>{u.goal}</h1>
      <p className="brief">
        {transfer
          ? "Đề mới · " + (d ? task(d, e, u.transfer) : u.transfer)
          : objective}
      </p>
      {d && (
        <>
          <small>
            9.1 · Đọc {d.minutes[0]} phút · Tập {d.minutes[1]} phút · Tự làm{" "}
            {d.minutes[2]} phút
          </small>
          <p>{d.input}</p>
          {!transfer && (
            <p>
              <b>Đề độc lập · </b>
              {d.assignment}
            </p>
          )}
        </>
      )}
      {course && !d && (
        <p>
          Bạn đang tiếp tục lượt cũ theo tiêu chí v1. Sau tự kiểm, chọn đề mới
          để học 9.1.
        </p>
      )}
      {!d && e.brief > 2 && (
        <p>
          Đổi vật liệu một lần nữa.{" "}
          {e.brief % 2
            ? "Giới hạn thời gian và tự chọn một cách kiểm khác lần trước."
            : "Đổi mục đích sử dụng, nêu hai ràng buộc mới trước khi làm."}
        </p>
      )}
      {kind >= 0 && (
        <>
          <label>
            Đề phong cách
            <select
              disabled={!book || busy}
              value={e.style ?? ""}
              onChange={(ev) => patch({ style: ev.target.value })}
            >
              <option value="">Tự chọn hướng</option>
              {styleBriefs.map(([name]) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </label>
          {style && <p>{style[kind + 1]}</p>}
        </>
      )}
      {!d && (
        <small>
          {gear(u.id)} Chuột, bàn phím và tai nghe ở mức nhỏ. Dùng project riêng
          và tệp bạn có quyền sử dụng. Ứng dụng không tự ghi âm.{" "}
          {a
            ? "Chuẩn bị một WAV ngắn. Stop để dừng."
            : b
              ? "Cần loop tám ô tự viết."
              : c
                ? "Giữ cố định một đoạn lead hoặc giọng hát."
                : ""}
        </small>
      )}
      {formNode}
      {d && !book && (
        <p>
          Mở sổ để chọn cách học, thực hành hoặc tự làm từ đề. Ghi tên tự chọn,
          không cần tài khoản.
        </p>
      )}
      {book && !d && (
        <details>
          <summary>Đầu vào, cách nộp và giới hạn</summary>
          <p>
            {u.level === 0
              ? "Dùng dự án thử và âm thanh ngắn do bạn chọn."
              : u.level === 1
                ? "Giữ lại vòng đang làm và phiên bản trước khi sửa."
                : u.level === 2
                  ? "Dùng vòng riêng hoặc demo đang xây, giữ riêng nguồn tham khảo hợp lệ."
                  : "Chuẩn bị dự án tự viết, phiên bản gốc và bản sao để so quyết định."}{" "}
            Ghi mã bản lưu, mốc nghe, điều đã thử và lý do.{" "}
            {u.level > 0 && "Nếu thiếu thiết bị, ghi rõ phần chưa kiểm."} Không
            lưu WAV hay MIDI gốc. Bạn tự đối chiếu trong FL Studio, ứng dụng
            không đọc project.
          </p>
          {u.legacy.length === 0 && (
            <p>Bài mở rộng, không có đánh giá kỹ năng cũ để chuyển.</p>
          )}
        </details>
      )}
      <fieldset disabled={busy || !book}>
        <div className="study-grid">
          <div>
            {d ? (
              <Teaching {...{ d, e, patch }} reveal={() => void revealHint()} />
            ) : (
              <section>
                <h2>
                  {u.level >= 3 || transfer || mode === 5
                    ? "Chỉ xem đề"
                    : "Thực hành trong FL Studio"}
                </h2>
                {!transfer && u.level < 3 && mode !== 5 && (
                  <>
                    {mode === 4 && !a ? (
                      <p>
                        Ghi hai nguyên nhân có thể xảy ra và một phép thử giúp
                        loại trừ trước khi mở gợi ý.
                      </p>
                    ) : (
                      <p>{u.test}</p>
                    )}
                    <details>
                      <summary>Giải thích thuật ngữ</summary>
                      {u.theory}
                    </details>
                  </>
                )}
                {c && !transfer && (
                  <p>
                    {u.theory} {u.test}
                  </p>
                )}
                {a && !transfer && (
                  <>
                    <label>
                      Bạn thấy gì khi phát?
                      <select
                        value={seen}
                        onChange={(ev) =>
                          patch({ observation: ev.target.value })
                        }
                      >
                        <option value="">Chọn quan sát</option>
                        <option>Vạch chạy ngoài clip</option>
                        <option>Kênh không nhảy</option>
                        <option>Kênh nhảy, Master im</option>
                        <option>Master nhảy, tai im</option>
                      </select>
                    </label>
                    {seen && (
                      <p>
                        {
                          [
                            "Đặt lại điểm bắt đầu, kiểm vùng lặp.",
                            "Thử Song rồi kiểm trạng thái bật của kênh.",
                            "Lần theo đường nối sang đầu ra tổng.",
                            "Dừng, giảm mức và kiểm thiết bị nghe.",
                          ][
                            [
                              "Vạch chạy ngoài clip",
                              "Kênh không nhảy",
                              "Kênh nhảy, Master im",
                              "Master nhảy, tai im",
                            ].indexOf(seen)
                          ]
                        }{" "}
                        Hãy thử trực tiếp. Ứng dụng không đọc Mixer.
                      </p>
                    )}
                  </>
                )}
                {(u.level >= 3 || u.id.endsWith(".10")) && !c && (
                  <details>
                    <summary>Khái niệm và giới hạn</summary>
                    {u.theory}
                  </details>
                )}
                {e.help >= 1 && (
                  <p>
                    1 ·{" "}
                    {a
                      ? "Tín hiệu ngừng ở đâu giữa tệp gốc và tai nghe?"
                      : b
                        ? "Cú trống bị che từ đầu nốt bass hay bởi đuôi nốt trước?"
                        : c
                          ? "Điểm căng còn nghe rõ nếu bỏ bè sát giọng nhất?"
                          : u.question}
                  </p>
                )}
                {e.help >= 2 && (
                  <p>
                    2 · {u.method}{" "}
                    {(transfer || u.level >= 3 || mode >= 4) && u.test}
                  </p>
                )}
                {e.help >= 3 && <p>3 · {u.fix}</p>}
                {e.help < 3 && (
                  <button onClick={() => void revealHint()}>
                    Gợi ý mức {e.help + 1}
                  </button>
                )}
                <p>
                  Đã dùng {e.help}/3 mức · Mở gợi ý sẽ lưu mức hỗ trợ ngay. Bạn
                  vẫn được tự kiểm.
                </p>
              </section>
            )}
            <section>
              <h2 id="proof91" tabIndex={-1}>
                Bằng chứng
              </h2>
              {text(
                "context",
                transfer
                  ? "Chất liệu mới và điều kiện đã đổi"
                  : d
                    ? d.predict
                    : "Dự đoán trước khi đo · khi sửa lỗi, ghi hai giả thuyết",
              )}
              {text(
                "marker",
                d
                  ? d.marker
                  : c
                    ? "Hai mốc · xử lý nốt căng và chỗ tranh với giọng"
                    : "Mốc nghe · ô, phách hoặc giây và điều bạn nghe",
              )}
              {text("product", "Sản phẩm · tên bản lưu, nguồn và quyền dùng")}
              {d?.participation && (
                <label>
                  Hình thức tham gia
                  <select
                    value={e.participant || ""}
                    onChange={(ev) =>
                      patch({
                        participant: ev.target.value as StudyLog["participant"],
                      })
                    }
                  >
                    <option value="">Chọn cho lượt này</option>
                    {Object.entries(participationLabels).map(([key, label]) => (
                      <option key={key} value={key}>
                        {label}
                      </option>
                    ))}
                  </select>
                  <small>
                    Chỉ ghi mã vai. Không ghi tên riêng. Lựa chọn này không xác
                    nhận quyền thu hay chia sẻ.
                  </small>
                </label>
              )}
              {d && <Evidence {...{ d, e, patch }} />}
              {d?.measure === "manifest" && (
                <ManifestCheck
                  key={u.id + "-" + e.brief + "-" + mediaVersion}
                  saved={e.timing}
                  save={(timing) => patch({ timing })}
                />
              )}
              {d?.measure === "abx" && (
                <BlindEvidence
                  key={u.id + "-" + e.brief + "-" + mediaVersion}
                  saved={e.timing}
                  save={(timing) => patch({ timing })}
                />
              )}
              {d?.media !== "none" && (
                <>
                  <p>
                    {a || d?.media === "single"
                      ? "Nộp WAV A sau khi mở lại."
                      : d?.media === "triple"
                        ? "Nộp WAV A, B và C cùng vùng. Cân mức nghe trước khi so."
                        : need.includes("B")
                          ? "Nộp WAV A và B cùng vùng. Cân mức nghe trước khi so."
                          : "Giữ bản trước và sau. Có thể chọn WAV để kiểm."}{" "}
                    Chọn lại tệp sau khi mở sổ. Chỉ lưu số đo.
                  </p>
                  {d?.measure === "keys" && (
                    <KeyMeasurements
                      key={u.id + "-" + e.brief + "-" + mediaVersion}
                      saved={e.timing}
                      save={(timing) => patch({ timing })}
                    />
                  )}
                  {b && (
                    <Groove
                      key={"m" + e.brief + "-" + mediaVersion}
                      {...{ e, patch, wait }}
                    />
                  )}
                  <Waves
                    edges={
                      u.id.startsWith("I08.") ||
                      u.id.startsWith("A07.") ||
                      u.id.startsWith("R04.")
                    }
                    revision={c}
                    measure={d?.measure}
                    key={e.brief + "-" + mediaVersion}
                    {...{ e, patch, wait }}
                    slots={
                      a || d?.media === "single"
                        ? ["A"]
                        : d?.media === "triple" ||
                            d?.media === "experiment" ||
                            (c && submitted && !transfer)
                          ? ["A", "B", "C"]
                          : ["A", "B"]
                    }
                  />
                </>
              )}
              <p>
                {d
                  ? missing && !ready
                    ? missing
                    : d.output
                  : nextStudy(u, e, !!due)}
              </p>
              <button disabled={!ready} onClick={() => save("submitted")}>
                Nộp bản này
              </button>
              {c && submitted && !transfer && (
                <>
                  <h3>Phản hồi mô phỏng · R03</h3>
                  <p>
                    Đoạn điệp khúc cần mở hơn nhưng giọng vẫn gần, giữ nguyên
                    tempo.
                  </p>
                  {text(
                    "feedback",
                    "Hai cách sửa, lựa chọn và cái giá phải trả · xuất bản C",
                  )}
                </>
              )}
            </section>
            <WorkForm {...{ e, patch, submitted }} />
          </div>
          <div>
            <section>
              <h2 id="review91" tabIndex={-1}>
                Tự kiểm · đề {e.brief}
              </h2>
              <p>
                {transfer
                  ? "Kiểm đúng ràng buộc mới và ghi thay đổi so với lượt trước."
                  : a
                    ? "Đường tiếng đã thông ở đâu? Sau khi mở lại, bạn có nghe đúng bản vừa giao không?"
                    : b
                      ? "Ghi cú kick cần giữ rõ, độ lơi muốn giữ và mốc so khi nghe đủ lớp. Không có stem hoặc MIDI thì chỉ kết luận điều nghe được."
                      : c
                        ? "Kiểm độ hợp đề, mạch câu, độ rõ của lead, bằng chứng A/B và lý do chọn. Nêu riêng đánh đổi ở hai mốc."
                        : objective}
              </p>
              <label>
                Quyết định
                <select
                  value={e.choice}
                  onChange={(ev) =>
                    patch({ choice: ev.target.value as StudyLog["choice"] })
                  }
                >
                  <option value="">Chọn sau khi đối chiếu</option>
                  <option value="own">
                    Giữ phương án riêng, kết hợp hoặc làm lại
                  </option>
                  {e.files.map((f) => (
                    <option key={f.slot}>{f.slot}</option>
                  ))}
                </select>
              </label>
              {text(
                "reason",
                a
                  ? "Đường tín hiệu bạn đã kiểm"
                  : "Lý do chọn và điều phải đánh đổi",
              )}
              {text(
                "result",
                a
                  ? "Bước sửa và kết quả nghe khi mở lại"
                  : "Phép thử loại trừ, bản sửa và tác dụng phụ",
              )}
              <label>
                Độ chắc chắn
                <select
                  value={e.confidence}
                  onChange={(ev) => patch({ confidence: ev.target.value })}
                >
                  <option value="">Chọn mức</option>
                  <option>
                    {d?.media === "none" ? "Cần kiểm thêm" : "Cần nghe thêm"}
                  </option>
                  <option>Khá rõ</option>
                  <option>Đã kiểm lại</option>
                </select>
              </label>
              {d ? (
                <Review91 {...{ d, e, patch }} />
              ) : (
                <details>
                  <summary>Đối chiếu 6 tiêu chí</summary>
                  {scales.map(([title, ...values], i) => (
                    <label key={title}>
                      {title}
                      <select
                        value={e.ratings[i]}
                        onChange={(ev) =>
                          patch({
                            ratings: e.ratings.map((v, j) =>
                              i === j ? Number(ev.target.value) : v,
                            ),
                          })
                        }
                      >
                        <option value={-1}>Chưa đủ dữ liệu</option>
                        {values.map((v, j) => (
                          <option key={v} value={j}>
                            {j} · {v}
                          </option>
                        ))}
                      </select>
                    </label>
                  ))}
                </details>
              )}
              {transfer && !e.help && (
                <label>
                  <input
                    type="checkbox"
                    checked={e.independent}
                    onChange={(ev) => patch({ independent: ev.target.checked })}
                  />{" "}
                  Tôi tự làm lại với sản phẩm khác, không xem lời giải
                </label>
              )}
              <p>
                {missing || "Đủ mục tự ghi. Chưa được người thật xác nhận."}
              </p>
              <button disabled={!!missing} onClick={() => save("checked")}>
                Lưu tự kiểm
              </button>
              {due &&
                d &&
                reviewDates(history).map((r) => (
                  <div key={r.challenge}>
                    <p>
                      {r.label} · {localDate(r.at)} UTC+7 ·{" "}
                      {r.done
                        ? "Đã thử lại độc lập"
                        : Date.now() < r.at
                          ? "Chưa tới hạn · luyện sớm không tính lần ôn"
                          : "Đã đến hạn · cần lượt mới độc lập"}
                    </p>
                    <button
                      disabled={dirty}
                      onClick={() => {
                        edit({
                          ...fresh(u, e.brief + 1),
                          challenge: r.challenge,
                        });
                        change(true);
                        say("");
                        window.scrollTo(0, 0);
                      }}
                    >
                      Đề {r.label}
                    </button>
                  </div>
                ))}
              {due && !d && (
                <p>
                  Ôn bằng đề khác từ{" "}
                  {new Date(
                    Date.parse(due.saved) + 48 * 3600000,
                  ).toLocaleString("vi")}
                  . Có thể luyện ngay.
                </p>
              )}
              {due && (
                <button
                  disabled={dirty}
                  onClick={() => {
                    edit(fresh(u, e.brief + 1));
                    change(true);
                    say("");
                    window.scrollTo(0, 0);
                  }}
                >
                  Làm đề mới
                </button>
              )}
            </section>
            {history
              .slice()
              .reverse()
              .map((r) => (
                <History key={r.revision} row={r} />
              ))}
          </div>
        </div>
      </fieldset>
      {book && (
        <div className="savebar">
          <button
            className="cta"
            disabled={!book || busy || (!!previous && !dirty)}
            onClick={() => save(dirty ? "draft" : "read")}
          >
            {dirty ? "Lưu nháp" : "Lưu điểm đọc"}
          </button>
          {dirty && (
            <button
              disabled={busy}
              onClick={() => {
                edit(previous?.entry ?? fresh(u, 1));
                resetMedia((v) => v + 1);
                change(false);
                say(
                  previous
                    ? "Đã trở lại bản lưu gần nhất."
                    : "Đã hủy phần chưa lưu.",
                );
              }}
            >
              Hủy sửa
            </button>
          )}
          <button
            disabled={!book || busy || !e.reason.trim()}
            onClick={() => save("skipped")}
          >
            Bỏ qua có lý do
          </button>
          <span role="status">
            {msg ||
              (dirty
                ? "Chưa lưu"
                : previous
                  ? phases[previous.entry.state]
                  : "")}
          </span>
          {d && (
            <>
              <button
                onClick={() => document.getElementById("proof91")?.focus()}
              >
                Bằng chứng
              </button>
              <button
                onClick={() => document.getElementById("review91")?.focus()}
              >
                Tự kiểm
              </button>
            </>
          )}
          {next && <Link to={root + "/" + next.id}>Tiếp · {next.id} →</Link>}
        </div>
      )}
      {blocker.state === "blocked" && (
        <div className="savebar" role="alert">
          Có thay đổi chưa lưu.<button onClick={blocker.reset}>Ở lại</button>
          <button disabled={busy} onClick={blocker.proceed}>
            Bỏ thay đổi
          </button>
        </div>
      )}
    </>
  );
}
function differentLengths(files: WaveProof[]) {
  const seconds = files.map((f) => f.seconds);
  return (
    seconds.length > 1 && Math.max(...seconds) - Math.min(...seconds) > 0.05
  );
}

function WaveFormat({
  proof: f,
  edges = false,
}: {
  proof: WaveProof;
  edges?: boolean;
}) {
  if (!f.channels || !f.subtype)
    return <small> · Chưa lưu định dạng. Chọn lại WAV để kiểm.</small>;
  return (
    <small>
      {" "}
      · {f.channels === 1 ? "Mono" : "Stereo"} · {f.subtype}
      {edges && f.leading_zero != null && f.trailing_zero != null && (
        <span className="wave-edges91">
          Khung mẫu bằng 0 sau giải mã trên mọi kênh · Đầu {f.leading_zero} (
          {(f.leading_zero / f.rate).toFixed(4)} s) · Cuối {f.trailing_zero} (
          {(f.trailing_zero / f.rate).toFixed(4)} s). Nhiễu rất nhỏ cũng có thể
          kết thúc khoảng này. Tự nghe điểm vào và đuôi.
        </span>
      )}
    </small>
  );
}
type Slot = WaveProof["slot"];
function Waves({
  revision,
  edges,
  measure,
  e,
  patch,
  slots,
  wait,
}: {
  e: StudyLog;
  patch: (p: Partial<StudyLog>) => void;
  revision: boolean;
  edges: boolean;
  measure?: DeepLesson["measure"];
  slots: Slot[];
  wait: (v: boolean) => void;
}) {
  const [files, choose] = useState<Partial<Record<Slot, File>>>({});
  const [urls, set] = useState<Partial<Record<Slot, string>>>({});
  const [names, nameFiles] = useState<Partial<Record<Slot, string>>>({});
  const refs = useRef<HTMLAudioElement[]>([]);
  const [warning, warn] = useState("");
  const [loading, setLoading] = useState(false);
  const live = useRef(new Set<string>());
  useEffect(() => {
    const all = live.current;
    return () => {
      all.forEach((url) => URL.revokeObjectURL(url));
      all.clear();
    };
  }, []);
  async function load(file: File, k: Slot) {
    setLoading(true);
    wait(true);
    try {
      const r = await fetch("/api/v1/self/wave?slot=" + k, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
        signal: AbortSignal.timeout(30000),
      });
      if (!r.ok) throw Error();
      const f: WaveProof = await r.json();
      if (e.files.some((x) => x.slot !== k && x.digest === f.digest))
        throw Error();
      const old = urls[k];
      if (old) {
        refs.current[slots.indexOf(k)]?.pause();
        URL.revokeObjectURL(old);
        live.current.delete(old);
      }
      const url = URL.createObjectURL(file);
      live.current.add(url);
      const next = { ...urls, [k]: url };
      const previous = e.files.find((x) => x.slot === k);
      const replacing =
        !!previous &&
        (previous.digest !== f.digest ||
          previous.rate !== f.rate ||
          previous.seconds !== f.seconds ||
          (previous.channels != null && previous.channels !== f.channels));
      const resetRevision =
        revision &&
        replacing &&
        k !== "C" &&
        e.files.some((x) => x.slot === "C");
      if (resetRevision && next.C) {
        refs.current[2]?.pause();
        live.current.delete(next.C);
        URL.revokeObjectURL(next.C);
        delete next.C;
      }
      set(next);
      nameFiles((oldNames) => ({
        ...oldNames,
        [k]: file.name,
        ...(resetRevision ? { C: undefined } : {}),
      }));
      if (measure === "spectrum" || measure === "levels") {
        const selected = { ...files, [k]: file };
        if (resetRevision) delete selected.C;
        choose(selected);
      }
      if (previous && !replacing) {
        // Refresh missing legacy metadata without erasing the learner's ratings.
        patch({ files: e.files.map((x) => (x.slot === k ? f : x)) });
      } else {
        patch({
          files: [
            ...e.files.filter(
              (x) => x.slot !== k && (!resetRevision || x.slot !== "C"),
            ),
            f,
          ],
          choice: "",
          ...(replacing
            ? { ratings: scales.map(() => -1), timing: "", confidence: "" }
            : {}),
          independent: false,
        });
      }
      warn(
        replacing
          ? "Đã đổi bản " +
              k +
              ". Kiểm lại mốc, nhận xét và mức tự chấm." +
              (resetRevision ? " Hãy nộp cặp mới trước khi chọn lại C." : "")
          : "",
      );
    } catch {
      warn(
        "Không nhận được WAV " +
          k +
          ". Kiểm tệp trùng, định dạng, dung lượng hoặc kết nối. Số đo đang hiện là bản trước.",
      );
    } finally {
      setLoading(false);
      wait(false);
    }
  }
  return (
    <>
      {slots.map((k, i) => {
        const f = e.files.find((x) => x.slot === k);
        return (
          <div key={k}>
            <label className="wave-picker91">
              <span>
                {loading
                  ? "Đang kiểm tệp…"
                  : urls[k]
                    ? "Đổi WAV " + k
                    : "Chọn WAV " + k}
              </span>
              <small>
                {urls[k]
                  ? names[k]
                  : f
                    ? "Đã lưu số đo · Chọn lại để nghe"
                    : "Chưa mở tệp"}
              </small>
              <input
                aria-label={"WAV " + k}
                type="file"
                accept=".wav"
                disabled={loading || !e.marker.trim()}
                onChange={(ev) => {
                  const file = ev.target.files?.[0];
                  ev.target.value = "";
                  if (file) void load(file, k);
                }}
              />
            </label>
            {urls[k] && (
              <audio
                controls
                key={urls[k]}
                aria-label={"Nghe " + k}
                src={urls[k]}
                ref={(n) => {
                  if (n) refs.current[i] = n;
                  else delete refs.current[i];
                }}
                onPlay={() =>
                  refs.current.forEach((n, j) => {
                    if (j !== i) n.pause();
                  })
                }
              />
            )}
            {urls[k] && f && (
              <ListeningTools
                key={"listen" + urls[k]}
                slot={k}
                stereo={f.channels === 2}
                expanded={measure === "stereo"}
                player={() => refs.current[i]}
              />
            )}
            {measure === "levels" && f && files[k] && (
              <LevelMeasurements
                key={"level" + urls[k]}
                file={files[k]}
                proof={f}
                saved={e.timing}
                save={(timing) => patch({ timing })}
              />
            )}
            {measure === "spectrum" && f && files[k] && (
              <SpectrumMeasurements
                key={urls[k]}
                file={files[k]}
                proof={f}
                saved={e.timing}
                save={(timing) => patch({ timing })}
              />
            )}
            {f && (
              <p>
                {k} · {f.seconds.toFixed(2)} s · {f.rate} Hz ·{" "}
                {f.peak
                  ? "đỉnh mẫu " + (20 * Math.log10(f.peak)).toFixed(1) + " dBFS"
                  : "im lặng"}{" "}
                · {urls[k] ? "đang mở" : "số đo đã lưu"}
                <WaveFormat proof={f} edges={edges} />
              </p>
            )}
          </div>
        );
      })}
      {(measure === "spectrum" || measure === "levels") && e.timing && (
        <div>
          <h3>
            {measure === "levels" ? "Mức đã ghi vào sổ" : "Phổ đã ghi vào sổ"}
          </h3>
          {e.timing.split("\n").map((line, i, all) => (
            <p key={i}>
              {line}{" "}
              <button
                type="button"
                onClick={() =>
                  patch({ timing: all.filter((_, j) => j !== i).join("\n") })
                }
              >
                Bỏ phép đo {i + 1}
              </button>
            </p>
          ))}
        </div>
      )}
      {urls.A && urls.B && (
        <div className="snav">
          <button
            onClick={() => {
              const node = refs.current[0];
              if (node) {
                node.currentTime = 0;
                void node.play().catch(() => warn("Chưa mở được bản A."));
              }
            }}
          >
            Nghe lại A từ đầu
          </button>
          {slots.map(
            (slot, i) =>
              urls[slot] && (
                <button
                  key={slot}
                  onClick={() => {
                    const position =
                      refs.current.find((n) => !n.paused)?.currentTime ?? 0;
                    const node = refs.current[i];
                    if (!node) return;
                    if (position >= node.duration)
                      return warn(
                        "Mốc nằm ngoài bản đích. Dừng rồi chọn vùng chung.",
                      );
                    node.currentTime = position;
                    void node
                      .play()
                      .catch(() =>
                        warn("Không phát được. Thử WAV PCM trên máy."),
                      );
                  }}
                >
                  So cùng mốc · {slot}
                </button>
              ),
          )}
          <button
            onClick={() => {
              const playing = refs.current.find((n) => !n.paused);
              if (!playing)
                return warn("Phát một bản rồi đánh dấu lúc đang nghe.");
              patch({
                marker: (
                  e.marker +
                  " · " +
                  playing.getAttribute("aria-label") +
                  " " +
                  playing.currentTime.toFixed(2) +
                  " s"
                ).slice(0, 400),
              });
            }}
          >
            Ghi mốc đang nghe
          </button>
        </div>
      )}
      {differentLengths(e.files) && (
        <p>
          Độ dài các bản khác nhau. Kiểm điểm đầu, vùng xuất và phần đuôi trước
          khi so. Không suy ra cùng tempo từ độ dài.
        </p>
      )}
      {warning && <p role="alert">{warning}</p>}
      <small>
        Ghi mốc trước để mở chọn tệp. WAV tối đa 96 MiB, 5 phút. Đỉnh mẫu toàn
        tệp, làm tròn 0,1 dB, không đo độ rõ hay chất lượng. Nghe lại ở mức nhỏ.
      </small>
      <button
        onClick={() =>
          refs.current.forEach((n) => {
            n.pause();
            n.currentTime = 0;
          })
        }
      >
        Dừng nghe
      </button>
    </>
  );
}

function Groove({
  e,
  patch,
  wait,
}: {
  e: StudyLog;
  patch: (p: Partial<StudyLog>) => void;
  wait: (v: boolean) => void;
}) {
  const [a, first] = useState<File>(),
    [b, second] = useState<File>(),
    [status, say] = useState(""),
    [selected, selectBar] = useState(1);
  async function measure() {
    if (!a || !b) return;
    wait(true);
    try {
      const res = await fetch("/api/v1/self/groove?size=" + a.size, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: new Blob([a, b]),
        signal: AbortSignal.timeout(15000),
      });
      if (!res.ok) throw Error();
      const lines: string[] = await res.json();
      patch({ timing: lines.join("\n").slice(0, 5900) });
      say("Đã đo cặp này.");
    } catch {
      say(
        "Chưa so được cặp mới. Kiểm kênh, nhịp, tempo cố định và kick. Giữ số đo trước nếu có.",
      );
    } finally {
      wait(false);
    }
  }
  return (
    <details>
      <summary>So đầu nốt và độ ngân MIDI · tùy chọn</summary>
      Chỉ xuất bass kênh 2 và kick nốt 36 kênh 10 giữ nguyên. Tám ô 4/4 từ đầu,
      cùng tempo cố định, tối đa 256 nốt và 512 KiB mỗi bản. Ghép cùng cao độ
      trong ±1/8 phách. Thiếu MIDI thì chỉ mô tả điều nghe thấy, không kết luận
      nguồn gây che.
      {[first, second].map((set, i) => (
        <label key={i}>
          MIDI {i ? "B" : "A"}
          <input
            type="file"
            accept=".mid,.midi"
            disabled={!e.marker.trim()}
            onChange={(ev) => {
              set(ev.target.files?.[0]);
              say("Đã đổi tệp. Số đo cũ chưa cập nhật.");
            }}
          />
        </label>
      ))}
      <button disabled={!a || !b} onClick={measure}>
        Đo thay đổi
      </button>
      <p>{status || "Số đã lưu nếu có. Chọn lại cả cặp khi đo lại."}</p>
      {e.timing && (
        <>
          <p>{e.timing.split("\n")[0]}</p>
          {e.timing
            .split("\n")
            .slice(1)
            .map((_, i) => (
              <button
                key={i}
                aria-pressed={selected === i + 1}
                onClick={() => selectBar(i + 1)}
              >
                Ô {i + 1}
              </button>
            ))}
          <p aria-live="polite">{e.timing.split("\n")[selected]}</p>
          <details>
            <summary>Xem cả tám ô</summary>
            {e.timing
              .split("\n")
              .slice(1)
              .map((line, i) => (
                <p key={i}>{line}</p>
              ))}
          </details>
        </>
      )}
      Độ phân giải theo tick từng bản, ms làm tròn. Không đo đuôi tiếng thực hay
      chấm độ hay.
    </details>
  );
}
