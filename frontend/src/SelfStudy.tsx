import { useEffect, useRef, useState } from "react";
import { Link, useParams, useBlocker, useLocation } from "react-router-dom";
import type {
  Lesson as Skill,
  Notebook,
  RecordEntry,
  StudyLog,
  Unit,
  UnitCard,
  DeepLesson,
} from "./models";
import { request } from "./http";
import {PracticeLink} from "./FoundationPractice"

import { useStages, ListenStage } from "./Stages10";
import { UnsavedChangesDialog } from "./UnsavedChangesDialog";
import { ManifestCheck } from "./ManifestCheck";
import { BlindEvidence } from "./BlindEvidence";
import { KeyMeasurements } from "./KeyMeasurements";
import { Teaching, Evidence, Review91, task } from "./DeepStudy";
import { localDate, reviewDates } from "./studyReview";
import { gear, styleBriefs } from "./styleBriefs";
import { missingWork, nextStudy, WorkForm } from "./StudyPortfolio";

import { root, modes, phases, scales } from "./studyLabels";
import { Waves, Groove, differentLengths } from "./StudyMedia";
import { Index, History, participationLabels } from "./StudyCatalog";
import { last, remember } from "./studyMemory";
import { jobs, park, type Kind } from "./work16";
import "./styles/lesson-calm.css";
import "./styles/selfstudy-calm.css";
function gallery(value:unknown):Kind|undefined{
  return typeof value==="string"&&Object.hasOwn(jobs,value)?value as Kind:undefined;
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
  const navigation = useLocation();
  const [fromWork,returnTo]=useState(()=>gallery(navigation.state?.fromWork));
  const [pending, setPending] = useState(() => {
    const recent = last();
    const book=navigation.state?.book as Notebook | undefined;
    if(book && navigation.state?.resumeStudy && typeof book.profile==="string" && typeof book.project==="string")
      return {book,id,anchor:typeof navigation.state.anchor==="string"?navigation.state.anchor:""};
    return navigation.state?.resumeStudy === true &&
      recent.book &&
      id &&
      (recent.id === id || recent.id === navigation.state?.anchor)
      ? { book: recent.book, id, anchor: recent.id }
      : undefined;
  });
  const restoring = pending && id === pending.id;
  useEffect(() => {
    if (!pending || !restoring) return;
    let live = true;
    request<RecordEntry[]>("self/read", "POST", pending.book)
      .then((entries) => {
        if (!live) return;
        if (pending.anchor && !entries.some((r) => r.entry.unit === pending.anchor)) {
          fail(
            "Chưa tìm thấy lượt lưu trong thư viện này. Kiểm tra lại tên sổ.",
          );
          return;
        }
        set(entries);
        open(pending.book);
      })
      .catch(() => {
        if (live)
          fail("Chưa đọc được sổ gần nhất. Kiểm tra kết nối rồi mở lại.");
      })
      .finally(() => {
        if (live) setPending(undefined);
      });
    return () => {
      live = false;
    };
  }, [pending, restoring]);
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
    <div className={"self" + (!id ? " selfCatalogMode" : "")}>
      {id && (
        <div className="snav">
          {fromWork && (
            <Link
              state={{ workKey: book && { ...book, kind: fromWork } }}
              to={jobs[fromWork].url}
            >
              ← Quay lại dự án · {jobs[fromWork].name}
            </Link>
          )}
          <Link
            state={{ resumeStudy: !!book, book, fromWork }}
            to={{
              pathname: root,
              search:
                id && typeof navigation.state?.catalogSearch === "string"
                  ? navigation.state.catalogSearch
                  : "",
            }}
          >
            Tự làm nhạc
          </Link>{" "}
          · FL Studio trên Windows · Ngoại tuyến
          {book && (
            <span>
              {book.profile} / {book.project}{" "}
              <button
                onClick={() => {
                  open(undefined);
                  returnTo(undefined);
                  set([]);
                }}
                disabled={!!id}
              >
                Đổi sổ ở mục lục
              </button>
            </span>
          )}
        </div>
      )}
      {problem && <p role="alert">{problem}</p>}
      {restoring ? (
        <p role="status">Đang khôi phục sổ và bước đã lưu…</p>
      ) : !units.length ? null : !id ? (
        <Index
          units={units}
          rows={rows}
          resume={{ resumeStudy: !!book, book, fromWork }}
          book={book}
          formNode={formNode}
          onCloseBook={() => {
            open(undefined);
            returnTo(undefined);
            set([]);
          }}
        />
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
  const asked = new URLSearchParams(window.location.search).get("style");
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
  const location = useLocation();
  const resumed = useRef(false);
  useEffect(() => {
    if (resumed.current || !book || !previous || !location.state?.resumeStudy)
      return;
    resumed.current = true;
    const target = document.querySelector<HTMLElement>(
      ".self .teaching .step91, .self .teaching .brief, .self #proof91",
    );
    if (target) {
      target.tabIndex = -1;
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: "center" });
    }
  }, [book, previous, location.state]);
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
        if(!gallery(location.state?.fromWork))park();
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
    if (!book || busy) return false;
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
        if(!gallery(location.state?.fromWork))park();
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
      return true;
    } catch (err) {
      say(
        err instanceof Error && err.message === "conflict"
          ? "Sổ đã thay đổi. Sao chép ghi chú trước khi mở lại."
          : "Chưa lưu. Kiểm kết nối, tệp và nội dung. Đề độc lập cần sản phẩm mới, không dùng lại WAV cũ.",
      );
      return false;
    } finally {
      wait(false);
    }
  }
  const due = history.find(
    (r) => r.entry.brief === 1 && r.entry.state === "checked",
  );
  const view = useStages(
    d,
    e,
    !!due && previous?.entry.state === "checked",
    !!book,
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
    <div {...view.frame}>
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
        <PracticeLink unit={u.id} book={book}/>
        {location.state?.pieceResume&&<Link to="/learn/foundation/piece" state={{foundationBook:book,pieceResume:location.state.pieceResume}}>Về ô đang sửa · bản {location.state.pieceResume.revision}</Link>}
        {/^F0[23]/.test(u.id)&&<Link state={{foundationBook:book}} to={"/learn/foundation/keys?unit="+u.id}>Phòng phím</Link>}
        {["F03.10","F04.08","F04.10","F05.10"].includes(u.id)&&<Link state={{foundationBook:book}} to="/learn/foundation/piece">Làm bản 16 ô</Link>}
        {["F03.01","F03.02","F03.03"].includes(u.id) && <Link state={{foundationBook:book}} to="/learn/foundation/degree">Chọn hợp âm trong giọng</Link>}
        {["Z02.03","F01.03","F02.04","F02.07","F03.06","F05.08"].includes(u.id) && <Link state={{foundationBook:book}} to={"/learn/foundation/sound?unit="+u.id}>Thử trên phím đàn</Link>}
      </div>
      <h1>{u.goal}</h1>
      {location.state?.resumeStudy &&
      previous?.entry.files.length &&
      mediaVersion === 0 ? (
        <p>
          Đã mở sổ và giữ số đo. Chọn lại WAV trên máy để nghe. Tệp gốc không
          lưu vào sổ.
        </p>
      ) : null}
      <p className="brief">
        {transfer
          ? "Đề mới · " + (d ? task(d, e, u.transfer) : u.transfer)
          : objective}
      </p>
      {view.toolbar}
      {d && (!view.guided || view.stage === 0) && (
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
      {kind >= 0 && (!view.guided || view.stage === 0) && (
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
      {d && view.guided && view.stage === 2 && (
        <ListenStage d={d} objective={objective} />
      )}
      <fieldset hidden={!book} disabled={busy || !book}>
        <div className="study-grid">
          <div>
            {d ? (
              <Teaching
                stage={view.guided ? view.stage : undefined}
                navigate={view.move}
                {...{ d, e, patch }}
                reveal={() => void revealHint()}
              />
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
              <div className="evaluation">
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
                      onChange={(ev) =>
                        patch({ independent: ev.target.checked })
                      }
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
              </div>
              <div className="reviewSchedule">
                {!due && view.guided && (
                  <p>
                    Hoàn tất tự kiểm để lên lịch ôn sau 48 giờ và 7 ngày. Bạn
                    vẫn có thể đọc lại lịch sử bên dưới.
                  </p>
                )}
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
                          view.move(0);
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
                      view.move(0);
                      window.scrollTo(0, 0);
                    }}
                  >
                    Làm đề mới
                  </button>
                )}
              </div>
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
          {view.bottom}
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
          {d && !view.guided && (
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
          {next && (!view.guided || view.stage === 6) && (
            <Link to={root + "/" + next.id}>Tiếp · {next.id} →</Link>
          )}
        </div>
      )}
      {blocker.state === "blocked" && (
        <UnsavedChangesDialog
          busy={busy}
          stay={blocker.reset}
          leave={blocker.proceed}
          save={() => save("draft")}
        />
      )}
    </div>
  );
}
