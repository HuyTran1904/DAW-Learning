import { Tutor, studyHeader, type Ticket } from "./Teacher15";
import { repeats } from "./practice17";
import { localDay, localDate } from "./studyReview";
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  House,
  Map,
  Headphones,
  SlidersHorizontal,
  FolderOpen,
  Undo2,
} from "lucide-react";
import type { PracticeGuide } from "./models";
import { answers, withFields, type Desk, type Fields, jobs } from "./work16";
import { Waves } from "./ListeningRoom";
import { Beat } from "./Trial16";
import { finalLabel } from "./handoff";
import "./project-coach.css";

const steps = [
  "Nghe",
  "Khoanh vùng",
  "Thử sửa",
  "So lại",
  "Trả lời",
  "Làm lại",
];
const levels = ["Từng bước", "Ít gợi ý", "Tự làm"];

export function ProjectCoach({
  desk,
  close,
}: {
  desk: Desk;
  close: () => void;
}) {
  const { data, log } = desk,
    v = answers(data),
    book = log!.key,
    kind = book.kind;
  const beat = kind === "beat",
    c =
      kind === "brief" &&
      (data.stage === 4 || (data.stage === 5 && v.coachPair === "C"));
  const memory = log!.practice;
  const n = log!.versions.length;
  const [page, go] = useState(Number(v.coachPage) || 0);
  const [plan, show] = useState<{ body: string; value: PracticeGuide }>();
  const [error, fail] = useState(false);
  const body = JSON.stringify({
    ...book,
    data: v.coachId ? withFields(data, { coachPair: c ? "C" : "AB" }) : data,
    revision: n,
  });
  const guide = plan?.value;
  const current = guide && plan?.body === body;
  const [quiet, hide] = useState(v.coachLevel === levels[2]);
  const dock = useRef<HTMLElement>(null);
  const level = v.coachLevel || levels[0];
  const scene =
    v.coachScene ||
    guide?.scene ||
    (beat ? "clap" : kind === "brief" ? "voice" : "loop");
  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        const response = await fetch("/api/v1/projects16/guide", {
          method: "POST",
          headers: { "x-classroom": "1", "content-type": "application/json" },
          body,
          signal: controller.signal,
        });
        if (!response.ok) throw Error();
        const value: PracticeGuide = await response.json();
        if (!controller.signal.aborted) {
          show({ body, value });
          fail(false);
        }
      } catch {
        if (!controller.signal.aborted) fail(true);
      }
    }, 120);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [body]);
  function put(fields: Fields) {
    const start = {
      coachId: v.coachId || crypto.randomUUID(),
      coachScene: scene,
      coachLevel: level,
      coachPair: c ? "C" : "AB",
    };
    const reset = Object.keys(fields).some((k) =>
      [
        "coachAccess",
        "coachBalanced",
        "coachNotes",
        "coachScene",
        "coachDecision",
        "coachResult",
        "coachGuess",
        "coachHeard",
        "coachChange",
        "coachReason",
        "coachLevel",
        "coachRequest",
      ].includes(k),
    );
    desk.change(
      withFields(data, {
        ...start,
        ...(reset ? { coachRef: "" } : {}),
        ...fields,
      }),
    );
  }
  function restart() {
    const clean = {
      ...data,
      answers: data.answers.filter(
        (a) => !a.key.startsWith("coach") && a.key !== "blindNote",
      ),
    };
    desk.change(
      withFields(clean, {
        coachId: crypto.randomUUID(),
        coachLevel: levels[Math.min(2, levels.indexOf(level) + 1)],
        coachPair: c ? "C" : "AB",
        coachScene: scene,
        coachHide: v.coachHide || "",
      }),
    );
    go(0);
    hide(level !== levels[0]);
    dock.current?.scrollTo(0, 0);
  }
  function field(
    key: string,
    label: string,
    options?: string[],
    selected?: string,
  ) {
    const value = v[key] ?? selected ?? "";
    return (
      <label>
        {label}
        {options ? (
          <select
            aria-label={label}
            value={value}
            onChange={(e) => {
              put({ [key]: e.target.value });
              if (key === "coachLevel") hide(e.target.value === levels[2]);
            }}
          >
            {!selected && <option value="">Chọn</option>}
            {options.map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        ) : (
          <input
            maxLength={700}
            value={value}
            onChange={(e) => put({ [key]: e.target.value })}
          />
        )}
      </label>
    );
  }
  function turn(i: number) {
    go(i);
    put({ coachPage: String(i) });
    dock.current?.focus();
    dock.current?.scrollTo(0, 0);
  }
  const main = c ? "changed" : kind === "brief" ? "region" : "marker";
  return (
    <section className="pcCoach" aria-label="Coach dự án">
      <aside className="pcRail">
        {(
          [
            ["/today", "Hôm nay", House],
            ["/learn", "Bản đồ kỹ năng", Map],
            ["/practice", "Luyện tập", Headphones],
            ["/studio", "Studio", SlidersHorizontal],
            ["/studio/portfolio", "Kho dự án", FolderOpen],
          ] as const
        ).map(([url, label, Icon]) => (
          <Link key={url} to={url} aria-label={label} title={label}>
            <Icon size={21} />
          </Link>
        ))}
      </aside>
      <header>
        <button onClick={close} autoFocus>
          <Undo2 size={16} /> Về dự án
        </button>
        <strong>
          {book.project} · {jobs[kind].steps[data.stage]}
        </strong>
        <span>Coach · trên máy</span>
      </header>
      <div className="pcStage">
        {beat ? (
          <Beat desk={desk} />
        ) : (
          <>
            <div className="pcCues">
              {field(main, "Mốc chính (m:ss)")}
              {field(c ? "control" : "coachControl", "Đối chứng (m:ss)")}
            </div>
            <Waves desk={desk} comparison={c} />
          </>
        )}
      </div>
      <aside className="pcDock" tabIndex={-1} ref={dock}>
        <nav>
          {steps.map((s, i) => (
            <button
              key={s}
              aria-current={i === page ? "step" : undefined}
              onClick={() => turn(i)}
            >
              {i + 1} · {s}
            </button>
          ))}
        </nav>
        <h2>{guide?.title || "Tự sửa bài"}</h2>
        {error && (
          <p role="alert">
            Chưa đọc được hướng dẫn trên máy. Giữ nháp và kiểm tra kết nối cục
            bộ.
          </p>
        )}
        {v.coachCheck && (
          <p className="pcWarn">
            Âm thanh hoặc mốc đã đổi. Nghe lại rồi mô tả kết quả mới. Xem ghi
            chú đã lưu trong lịch sử.
          </p>
        )}
        {memory && (
          <small className="telemetry">
            Sổ · {memory.count} lượt · {memory.status}
          </small>
        )}
        {page === 0 && (
          <>
            {!beat && guide && (
              <label>
                Tình huống
                <select
                  value={scene}
                  onChange={(e) =>
                    put({
                      coachScene: e.target.value,
                      coachResult: "",
                      coachGuess: "",
                      coachChange: "",
                      coachDecision: "",
                      coachReason: "",
                    })
                  }
                >
                  {guide.topics.map((t) => (
                    <option key={t.code} value={t.code}>
                      {t.title}
                    </option>
                  ))}
                </select>
              </label>
            )}
            {scene === "harmony" &&
              field("coachNotes", "Nốt chính và nốt bè cùng lúc")}
            {field("coachAim", "Bạn muốn thay đổi điều gì?")}
            {!beat &&
              current &&
              !v.coachResult &&
              guide.suggested !== scene && (
                <button onClick={() => put({ coachScene: guide.suggested })}>
                  Thử theo mục tiêu ·{" "}
                  {guide.topics.find((t) => t.code === guide.suggested)?.title}
                </button>
              )}
            {!beat && !data.waves.length && (
              <small>Chưa có WAV · chỉ ghi nhận điều bạn tự nghe.</small>
            )}
            {!beat &&
              scene !== "level" &&
              field("coachAccess", "Tư liệu để thử", [
                "Có project",
                "Chỉ có stereo",
              ])}
            {field("coachLevel", "Mức hỗ trợ", levels, level)}
            {field("coachHeard", "Bạn nghe thấy gì?")}
            {current && guide.missing && v.coachAim && (
              <p className="pcWarn">{guide.missing}</p>
            )}
            {!quiet && level === levels[0] && guide && (
              <details>
                <summary>Giải thích và ví dụ</summary>
                {guide.term}
                <p>{guide.example}</p>
              </details>
            )}
          </>
        )}
        {page === 1 && (
          <>
            {field("coachGuess", "Giả thuyết của bạn")}
            <button aria-pressed={quiet} onClick={() => hide(!quiet)}>
              {quiet ? "Xem gợi ý" : "Ẩn gợi ý"}
            </button>
            {current &&
              guide.evidence.map((x, i) => (
                <details key={i}>
                  <summary>
                    {x.source}
                    {x.source === "Số đo trong sổ"
                      ? " " + x.text.split(" · ")[0]
                      : ""}{" "}
                    · {x.reference}
                  </summary>
                  <p>{x.text}</p>
                  <p>{x.limit}</p>
                  {x.check}
                </details>
              ))}
            <p>
              {beat
                ? "Lưới cho biết phách đổi. Hãy tự kiểm khi ẩn tên."
                : "Chưa biết · bản stereo chưa tách được ảnh hưởng của từng kênh."}
            </p>
            {!quiet &&
              guide?.hypotheses
                .slice(0, level === levels[0] ? 2 : 1)
                .map((h) => <p key={h}>Có thể thử · {h}</p>)}
          </>
        )}
        {page === 2 && (
          <>
            <p>Giữ bản gốc. Làm trên bản sao để có thể hoàn tác.</p>
            {current && (!quiet || guide.missing) && <p>{guide.action}</p>}
            {field("coachChange", "Một thay đổi đã thử")}
            {level === levels[2] && (
              <>
                <p>{guide?.request}</p>
                {field("coachRequest", "Xử lý yêu cầu phát sinh")}
              </>
            )}
            {!quiet && <p>{guide?.compare}</p>}
          </>
        )}
        {page === 3 && (
          <>
            {scene === "level" &&
              field("coachBalanced", "Mức nghe", [
                "Đã so cùng mức",
                "Chưa cân",
              ])}
            {field("coachResult", "Kết quả tự nghe", [
              "Tốt hơn",
              "Kém hơn",
              "Có đánh đổi",
              "Chưa phân biệt được",
            ])}
            {field("coachDecision", "Xử lý bản thử", ["Giữ", "Bỏ", "Thử tiếp"])}
            {field("coachReason", "Căn cứ và tác dụng phụ")}
            {current && v.coachResult && (
              <>
                <p>{guide.missing || guide.unresolved}</p>
                {!quiet && !guide.missing && guide.retry && (
                  <p>{guide.retry}</p>
                )}
              </>
            )}
            {kind === "brief" && (
              <small>{finalLabel(v)} · Chốt gói riêng trong dự án.</small>
            )}
          </>
        )}
        {page === 4 && (
          <>
            <p>
              Viết 2–3 câu về yêu cầu, cách thử, kết quả và điều cần hỏi thêm.
            </p>
            <label>
              Nháp riêng cho khách
              <textarea
                rows={5}
                maxLength={700}
                value={v.coachClient ?? ""}
                onChange={(e) => put({ coachClient: e.target.value })}
              />
            </label>
            <h3>Xem trước riêng tư</h3>
            <blockquote>{v.coachClient || "Chưa viết"}</blockquote>
            {kind === "brief" && (
              <button
                disabled={!v.coachClient}
                onClick={() => put({ publicResult: v.coachClient })}
              >
                Chép vào kết quả công khai
              </button>
            )}
            <small>Không tự gửi đi.</small>
          </>
        )}
        {page === 5 && current && (
          <>
            {memory?.reasons.length === 2 && v.coachHide !== "yes" && (
              <div>
                <strong>Thử lại trước khi sửa thêm</strong>
                <p>{guide.retry || guide.compare}</p>
              </div>
            )}
            <h3>Thử trên chất liệu khác</h3>
            <p>{guide.transfer}</p>
            <details>
              <summary>Vì sao có gợi ý này?</summary>
              {guide.reason}
              {memory?.reasons.length === 2 &&
                v.coachHide !== "yes" &&
                memory.reasons.map((x) => <p key={x}>{x}</p>)}
            </details>
            <Link
              to={"/learn/self/" + guide.next_unit}
              state={{
                resumeStudy: true,
                book: { profile: book.profile, project: book.project },
                fromWork: kind,
              }}
            >
              {guide.next_goal}
            </Link>
            <button
              onClick={() =>
                put({
                  coachOther: v.coachOther ? "" : "yes",
                  coachNext: "",
                  coachRef: "",
                })
              }
            >
              Đổi gợi ý
            </button>
            <button
              onClick={() => put({ coachHide: v.coachHide ? "" : "yes" })}
            >
              {v.coachHide ? "Bật gợi ý cá nhân" : "Ẩn gợi ý cá nhân"}
            </button>
            <p>
              {v.coachRef && !v.coachCheck
                ? "Đã ghi tự nhận xét. Chưa chấm kỹ năng."
                : guide.missing ||
                  (!guide.can_finish
                    ? "Ghi mô tả, giả thuyết, điều đã thử và quyết định ở bốn bước đầu."
                    : guide.status)}
            </p>
            <button
              className="action10"
              disabled={
                !guide.can_finish ||
                (!!v.coachRef && memory?.status !== "Cần kiểm lại") ||
                desk.busy ||
                desk.reading
              }
              onClick={() =>
                desk.save(
                  withFields(data, {
                    coachCheck: "",
                    coachRef: String(n + 1),
                    coachPair: c ? "C" : "AB",
                    coachSkill: guide.skill,
                    coachNext: guide.next_unit,
                  }),
                )
              }
            >
              Lưu kết quả lượt này
            </button>
            {memory && (
              <button
                onClick={restart}
                disabled={desk.dirty || desk.busy || desk.reading}
              >
                Lượt mới · giảm gợi ý
              </button>
            )}
            {repeats(log!).map((t) => (
              <Link
                key={t.label}
                to={"/progress/calendar?day=" + localDay(t.at)}
              >
                Ôn sau {t.label} · {localDate(t.at)}
              </Link>
            ))}
          </>
        )}
        {(page === 1 || page === 3) && current && !desk.reading && (
          <PracticeTutor
            key={body}
            scene={scene}
            level={level}
            outcome={v.coachResult || ""}
          />
        )}
        {page < 5 && (
          <button className="action10" onClick={() => turn(page + 1)}>
            Tiếp · {steps[page + 1]}
          </button>
        )}
      </aside>
    </section>
  );
}

function PracticeTutor(props: {
  scene: string;
  level: string;
  outcome: string;
}) {
  const [ticket, set] = useState<Ticket>();
  const [message, notify] = useState("");
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), []);
  async function preview() {
    const req = new AbortController();
    pending.current = req;
    notify("Đang chuẩn bị trên máy…");
    try {
      const r = await fetch("/api/v1/projects16/preview", {
        method: "POST",
        headers: {
          ...studyHeader("project"),
          "x-classroom": "1",
          "content-type": "application/json",
        },
        body: JSON.stringify(props),
        signal: req.signal,
      });
      if (!r.ok) throw Error();
      const answer = await r.json();
      if (!req.signal.aborted) {
        set(answer);
        notify("");
      }
    } catch {
      if (!req.signal.aborted)
        notify("Chưa tạo được lượt. Tiếp tục với gợi ý trên máy.");
    }
  }
  return (
    <details>
      <summary>Hỏi thêm · AI tùy chọn</summary>
      {ticket ? (
        <Tutor ticket={ticket} />
      ) : (
        <>
          <p>
            Chỉ dùng chủ đề, mức hỗ trợ và lựa chọn tự báo. Giữ tệp và lời nhắn
            trên máy.
          </p>
          <button disabled={!!message} onClick={() => void preview()}>
            Xem trước khi gửi
          </button>
          <small>{message}</small>
        </>
      )}
    </details>
  );
}
