import { nextAction } from "./practice17";
import { ProjectCoach } from "./ProjectCoach";
import { AudioSession } from "./AudioSession";
import { useEffect, useRef, useState } from "react";
import { Link, useBlocker, useLocation } from "react-router-dom";
import { request } from "./http";
import type {
  Notebook,
  ProjectKey,
  ProjectWrite,
  WorkData,
  WorkLog,
} from "./models";
import { last } from "./studyMemory";
import {
  activate,
  bookOf,
  idea,
  jobs,
  selected,
  type Desk,
  type Kind,
} from "./work16";
import { Beat, Demo } from "./Trial16";
import { Brief, Engagement } from "./Brief16";
import { freshDraft, reconcile } from "./evidence17";
import { answerLabel } from "./singer16";
import { LegacyLink } from "./WorkParts";
import "./project16.css";

export default function Project16({ kind }: { kind: Kind }) {
  return <Editor key={kind} kind={kind} />;
}

function Editor({ kind }: { kind: Kind }) {
  const route = useLocation();
  const [coaching, coach] = useState(!!route.state?.workCoach);
  const [recent] = useState<ProjectKey | undefined>(() => {
    const key = route.state?.workKey;
    return key?.kind === kind &&
      typeof key.profile === "string" &&
      typeof key.project === "string"
      ? key
      : selected(kind);
  });
  const [form, edit] = useState<Notebook>(() =>
    recent ? bookOf(recent) : (last().book ?? { profile: "", project: "" }),
  );
  const [log, update] = useState<WorkLog>();
  const [data, set] = useState<WorkData>(idea);
  const [dirty, mark] = useState(false);
  const [busy, wait] = useState(!!recent);
  const [readingWave, measuring] = useState(false);
  const [deliveryBusy, setDelivery] = useState(false);
  const reading = readingWave || deliveryBusy;
  const [session, newSession] = useState(0);
  const [linked, link] = useState(false);
  const [message, say] = useState("");
  const [error, fail] = useState("");
  const [show, setShow] = useState(false);
  const [conflict, clash] = useState(false);
  const [review, inspect] = useState(0);
  const pending = useRef<ProjectWrite | undefined>(undefined);
  const edited = useRef(false);
  const blocker = useBlocker(dirty || busy || reading);
  const latest = log?.versions.at(-1);
  const previous = log?.versions.find((v) => v.revision === review);
  const needsLink = !!log?.existing && !latest;
  useEffect(() => {
    if (!dirty && !busy && !reading) return;
    function warn(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = true;
    }
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty, busy, reading]);
  function accept(next: WorkLog, keep = false) {
    const saved = next.versions.at(-1);
    update(next);
    edit(bookOf(next.key));
    link(false);
    clash(false);
    inspect(0);
    if (!keep) {
      set(saved?.data ?? idea());
      mark(false);
    }
    pending.current = undefined;
    setShow(false);
    say(
      saved
        ? "Đã mở bản " + saved.revision + "."
        : "Sổ đã mở. Bấm lưu để tạo phiên bản đầu.",
    );
    const remembered = !saved || activate(next.key);
    if (!remembered) say("Sổ đã mở. Trình duyệt không ghi nhớ tên sổ.");
    return remembered;
  }
  useEffect(() => {
    if (!recent) return;
    let live = true;
    request<WorkLog>("projects16/read", "POST", recent)
      .then((r) => {
        if (!live) return;
        if (!r.versions.length) throw Error();
        accept(r);
      })
      .catch(() => {
        if (live)
          fail("Không mở được dự án gần nhất. Kiểm tra thư viện và mở lại sổ.");
      })
      .finally(() => {
        if (live) wait(false);
      });
    return () => {
      live = false;
    };
  }, [recent]);
  async function open(key: ProjectKey, discard = false) {
    wait(true);
    fail("");
    say("");
    try {
      const next = await request<WorkLog>("projects16/read", "POST", key);
      if (
        dirty &&
        log &&
        !discard &&
        (log.key.profile !== next.key.profile ||
          log.key.project !== next.key.project) &&
        (data.answers.some((a) =>
          ["legacy", "refAB", "refC", "finalSlot", "coachId"].includes(a.key),
        ) ||
          (kind === "brief" &&
            data.answers.some(
              (a) =>
                a.key.endsWith("_target") ||
                [
                  "scope",
                  "ask",
                  "extra",
                  "decision",
                  "versionC",
                  "after",
                ].includes(a.key),
            )))
      ) {
        fail(
          "Liên kết và phản hồi thuộc sổ cũ. Lưu trong sổ gốc hoặc bỏ thay đổi trước khi đổi sổ.",
        );
        clash(true);
        return;
      }
      if (dirty && !discard && next.versions.length) {
        fail(
          "Đã có phiên bản. Đổi tên để giữ bản chưa lưu hoặc chọn bỏ thay đổi và mở lại.",
        );
        clash(true);
        return;
      }
      newSession((n) => n + 1);
      accept(next, dirty && !discard);
    } catch {
      fail(
        "Chưa mở được sổ. Kiểm tra tên và kết nối với ứng dụng rồi thử lại.",
      );
    } finally {
      wait(false);
    }
  }
  function change(next: WorkData) {
    set(reconcile(data, next, kind));
    mark(true);
    say("");
    if (pending.current) edited.current = true;
  }
  async function save(next: WorkData) {
    if (!log || busy || reading || (needsLink && !linked)) return;
    wait(true);
    fail("");
    say("");
    mark(true);
    if (!pending.current) edited.current = false;
    const body: ProjectWrite = pending.current ?? {
      ...log.key,
      revision: latest?.revision ?? 0,
      operation: crypto.randomUUID(),
      data: next,
      linked,
    };
    pending.current = body;
    try {
      const result = await request<WorkLog>("projects16/save", "POST", body);
      const remembered = accept(result, edited.current);
      if (edited.current) {
        set((current) => {
          const latestSaved = result.versions.at(-1)!;
          const retained = current.answers.map((a) => {
            if (
              !["refAB", "refC", "refPack", "coachRef"].includes(a.key) ||
              a.value !== String(latestSaved.revision)
            )
              return a;
            const already = latestSaved.data.answers.some(
              (x) => x.key === a.key && x.value === a.value,
            );
            return already
              ? a
              : { ...a, value: String(latestSaved.revision + 1) };
          });
          return { ...current, answers: retained, stage: body.data.stage };
        });
        mark(true);
        say(
          "Đã xác nhận bản " +
            result.versions.at(-1)?.revision +
            ". Có sửa mới chưa lưu. Bấm Lưu phiên bản để giữ riêng.",
        );
        return;
      }
      say(
        "Đã lưu bản " +
          result.versions.at(-1)?.revision +
          " trên máy." +
          (remembered ? "" : " Hãy ghi lại tên sổ để mở lại."),
      );
    } catch (e) {
      if (e instanceof Error && e.message === "conflict") {
        pending.current = undefined;
        clash(true);
        fail(
          "Sổ vừa thay đổi. Bản đang sửa vẫn ở đây. Mở tên mới để giữ riêng hoặc bỏ thay đổi rồi đọc lại.",
        );
        setShow(true);
      } else if (e instanceof Error && e.message === "invalid-project") {
        pending.current = undefined;
        fail(
          "Dữ liệu chưa hợp lệ. Kiểm tra mốc, phiếu và liên kết bản nghe rồi lưu lại.",
        );
      } else
        fail(
          "Chưa xác nhận lưu. Bấm lưu lại để xác nhận đúng yêu cầu trước. Sửa mới sẽ được giữ riêng.",
        );
    } finally {
      wait(false);
    }
  }
  const desk: Desk = {
    reading,
    data,
    log,
    dirty,
    busy,
    change,
    save,
    measuring,
    setDelivery,
    deliveryBusy,
  };
  return (
    <div
      className={
        "work16" +
        (coaching && log && (!needsLink || linked) ? " focusCoach" : "")
      }
    >
      <div className="workBar">
        <Link to="/today">← Hôm nay</Link>
        <span>Phòng thực hành · Lưu trên PC</span>
        <Link to="/studio/portfolio">Portfolio</Link>
        <Link to="/learn/foundation/production" state={{foundationBook:form}}>Sản xuất từ 16 ô</Link>
      </div>
      <h1>{jobs[kind].name}</h1>
      {blocker.state === "blocked" && (
        <div role="alert" className="workWarn">
          {busy || reading
            ? "Đang xử lý. Vui lòng đợi."
            : "Bạn còn thay đổi chưa lưu."}
          <button autoFocus onClick={blocker.reset}>
            Ở lại
          </button>
          <button disabled={busy || reading} onClick={blocker.proceed}>
            Bỏ thay đổi và rời trang
          </button>
        </div>
      )}
      {busy && !log && recent ? (
        <p role="status">Đang đọc dự án…</p>
      ) : (
        <fieldset disabled={busy && !pending.current}>
          {kind === "beat" && !coaching && <Beat key={JSON.stringify(log?.key)} desk={desk} />}
          {log && (
            <div className="workBar">
              <strong>
                {log.key.profile} / {log.key.project} ·{" "}
                {latest ? "Bản " + latest.revision : "Mới"}
              </strong>
              <button disabled={busy} onClick={() => setShow(!show)}>
                Đổi dự án
              </button>
              {["beat", "demo", "brief"].includes(kind) && (
                <button
                  disabled={busy || reading || (needsLink && !linked)}
                  onClick={() => coach(true)}
                >
                  Coach dự án
                </button>
              )}
            </div>
          )}
          {(!log || show) && (
            <form
              className="workCard"
              onSubmit={(e) => {
                e.preventDefault();
                void open({ ...form, kind });
              }}
            >
              <h2>{kind === "beat" ? "Giữ ý tưởng này" : "Chọn sổ dự án"}</h2>
              <p>
                Dùng cùng hồ sơ và tên dự án để tiếp tục. Dùng tên mới để tạo
                sổ. Không cần tài khoản hay tên thật.
              </p>
              <div className="workFields">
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
              </div>
              <button
                disabled={busy || !form.profile.trim() || !form.project.trim()}
              >
                Mở hoặc tạo dự án
              </button>
            </form>
          )}
          {needsLink && (
            <label>
              <input
                type="checkbox"
                checked={linked}
                onChange={(e) => link(e.target.checked)}
              />
              Liên kết với sổ đã có · {log.key.profile} / {log.key.project}
            </label>
          )}
          <fieldset
            key={session + JSON.stringify(log?.key)}
            disabled={needsLink && !linked}
          >
            <AudioSession>
              {coaching && log && (!needsLink || linked) ? (
                <ProjectCoach
                  key={session}
                  desk={desk}
                  close={() => coach(false)}
                />
              ) : (
                <>
                  {log && (
                    <>
                      <p>
                        <strong>Tiếp theo · </strong>
                        {nextAction(data, kind)}
                      </p>
                      <LegacyLink desk={desk} />
                    </>
                  )}
                  {log && kind === "demo" && <Demo desk={desk} />}
                  {log && kind === "brief" && <Brief desk={desk} />}
                  {log && (kind === "free" || kind === "paid") && (
                    <Engagement desk={desk} />
                  )}
                </>
              )}
            </AudioSession>
          </fieldset>
          <div className="workBar workSave">
            {coaching && (
              <small className="pcKeys">
                1 / 2 · đổi bản{kind === "beat" ? "  |  " : "  |  L · lặp  |  "}Space · phát  |  Esc · dừng
              </small>
            )}
            {log && (
              <button
                className="action10"
                disabled={
                  busy ||
                  reading ||
                  (!dirty && !!latest) ||
                  (needsLink && !linked)
                }
                onClick={() => save(data)}
              >
                Lưu phiên bản
              </button>
            )}
            <span role="status">
              {busy ? "Đang xử lý…" : message || (dirty ? "Chưa lưu" : "")}
            </span>
            {error && <span role="alert">{error}</span>}
            {conflict && (
              <button
                disabled={busy}
                onClick={() => void open(log?.key ?? { ...form, kind }, true)}
              >
                Bỏ thay đổi và đọc lại
              </button>
            )}
          </div>
          {latest && (
            <details className="workCard">
              <summary>Lịch sử · {log?.versions.length} phiên bản</summary>
              <label>
                Xem lại
                <select
                  value={review}
                  onChange={(e) => inspect(Number(e.target.value))}
                >
                  <option value={0}>Chọn bản lưu</option>
                  {log?.versions.map((v) => (
                    <option key={v.revision} value={v.revision}>
                      Bản {v.revision} ·{" "}
                      {new Date(v.saved).toLocaleString("vi")}
                    </option>
                  ))}
                </select>
              </label>
              {previous && (
                <>
                  <p>
                    {jobs[kind].steps[previous.data.stage]}
                    {kind === "beat" &&
                      " · " +
                        previous.data.pads
                          .map((p) => (p ? "Vỗ" : "Nghỉ"))
                          .join(" / ")}
                  </p>
                  {previous.data.answers
                    .filter(
                      (a) =>
                        ![
                          "coachPair",
                          "coachId",
                          "coachSkill",
                          "coachNext",
                          "coachPage",
                          "coachOther",
                          "coachScene",
                          "coachHide",
                          "finalDigest",
                          "vocalFile",
                          "instrumentalFile",
                        ].includes(a.key),
                    )
                    .map((a) => (
                      <p key={a.key}>
                        {answerLabel(a.key)} · {a.value}
                      </p>
                    ))}
                  {previous.data.waves.map((w) => (
                    <p key={w.slot}>
                      WAV {w.slot} · {w.seconds} giây · {w.digest.slice(0, 8)}
                    </p>
                  ))}
                  <button
                    disabled={dirty || busy || reading}
                    onClick={() => change(freshDraft(previous.data))}
                  >
                    Dùng làm nháp mới
                  </button>
                </>
              )}
            </details>
          )}
        </fieldset>
      )}
    </div>
  );
}
