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
import { answerLabel } from "./singer16";
import { LegacyLink } from "./WorkParts";
import "./project16.css";

export default function Project16({ kind }: { kind: Kind }) {
  return <Editor key={kind} kind={kind} />;
}

function Editor({ kind }: { kind: Kind }) {
  const route = useLocation();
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
  const [reading, measuring] = useState(false);
  const [linked, link] = useState(false);
  const [message, say] = useState("");
  const [error, fail] = useState("");
  const [show, setShow] = useState(false);
  const [conflict, clash] = useState(false);
  const [review, inspect] = useState(0);
  const pending = useRef<ProjectWrite | undefined>(undefined);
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
        (data.answers.some((a) => a.key === "legacy") ||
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
    set(next);
    mark(true);
    say("");
    pending.current = undefined;
  }
  async function save(next: WorkData) {
    if (!log || busy || reading || (needsLink && !linked)) return;
    wait(true);
    fail("");
    say("");
    mark(true);
    set(next);
    const body: ProjectWrite =
      pending.current?.data === next
        ? pending.current
        : {
            ...log.key,
            revision: latest?.revision ?? 0,
            operation: crypto.randomUUID(),
            data: next,
            linked,
          };
    pending.current = body;
    try {
      const result = await request<WorkLog>("projects16/save", "POST", body);
      const remembered = accept(result);
      say(
        "Đã lưu bản " +
          result.versions.at(-1)?.revision +
          " trên máy." +
          (remembered ? "" : " Hãy ghi lại tên sổ để mở lại."),
      );
    } catch (e) {
      if (e instanceof Error && e.message === "conflict") {
        clash(true);
        fail(
          "Sổ vừa thay đổi. Bản đang sửa vẫn ở đây. Mở tên mới để giữ riêng hoặc bỏ thay đổi rồi đọc lại.",
        );
        setShow(true);
      } else
        fail("Chưa xác nhận lưu. Kiểm tra kết nối, dữ liệu và bấm lưu lại.");
    } finally {
      wait(false);
    }
  }
  const desk: Desk = { data, log, dirty, busy, change, save, measuring };
  return (
    <div className="work16">
      <div className="workBar">
        <Link to="/today">← Hôm nay</Link>
        <span>Phòng thực hành · Lưu trên PC</span>
        <Link to="/studio/portfolio">Portfolio</Link>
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
        <fieldset disabled={busy || reading}>
          {kind === "beat" && <Beat desk={desk} />}
          {log && (
            <div className="workBar">
              <strong>
                {log.key.profile} / {log.key.project} ·{" "}
                {latest ? "Bản " + latest.revision : "Mới"}
              </strong>
              <button onClick={() => setShow(!show)}>Đổi dự án</button>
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
              <button disabled={!form.profile.trim() || !form.project.trim()}>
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
            key={JSON.stringify(log?.key)}
            disabled={needsLink && !linked}
          >
            {log && <LegacyLink desk={desk} />}
            {log && kind === "demo" && <Demo desk={desk} />}
            {log && kind === "brief" && <Brief desk={desk} />}
            {log && (kind === "free" || kind === "paid") && (
              <Engagement desk={desk} />
            )}
          </fieldset>
          <div className="workBar workSave">
            {log && (
              <button
                className="action10"
                disabled={(!dirty && !!latest) || (needsLink && !linked)}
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
                  {previous.data.answers.map((a) => (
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
                    disabled={dirty}
                    onClick={() => change(previous.data)}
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
