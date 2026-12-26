import { useEffect, useState } from "react";
import { request } from "./http";
import type { Detail, Notes, Explanation } from "./models";

const steps = [
  ["studied", "Tôi đã học phần lý thuyết"],
  ["practiced", "Tôi đã làm bài trong DAW"],
  ["reviewed", "Tôi đã tự nghe và đối chiếu"],
] as const;

export function LessonBody({
  id,
  refresh,
}: {
  id: string;
  refresh: () => void;
}) {
  const [lesson, set] = useState<Detail>();
  const [status, say] = useState("");
  const [result, show] = useState<Explanation>();
  const [busy, wait] = useState(false);
  const url = "lessons/" + id;
  function load() {
    request<Detail>(url)
      .then(set)
      .catch(() => say("Không tải được bài"));
  }
  useEffect(load, [url]);
  if (!lesson)
    return status ? (
      <button onClick={load}>{status} · Thử lại</button>
    ) : (
      <p>Đang mở bài…</p>
    );
  const { notes } = lesson;
  async function save() {
    if (!lesson) return;
    wait(true);
    say("Đang lưu…");
    try {
      const saved = await request<Notes>(url, "PUT", notes);
      set({ ...lesson, notes: saved });
      say("Đã lưu tiến độ");
      refresh();
    } catch (e) {
      say(
        e instanceof Error && e.message === "conflict"
          ? "Một tab khác vừa sửa. Sao chép ghi chú trước khi tải lại."
          : "Chưa lưu. Kiểm tra kết nối rồi thử lại.",
      );
    } finally {
      wait(false);
    }
  }
  async function answer(choice: string) {
    wait(true);
    show(undefined);
    try {
      show(await request<Explanation>(url + "/answer", "POST", { choice }));
      refresh();
    } catch {
      say("Không lưu được câu trả lời. Hãy thử lại.");
    } finally {
      wait(false);
    }
  }
  function change(patch: Partial<Notes>) {
    if (!lesson) return;
    set({ ...lesson, notes: { ...notes, ...patch } });
    say("Có thay đổi chưa lưu");
  }
  return (
    <>
      <div className="lessonPhases" aria-hidden="true">
        <div className={"phaseChip" + (notes.studied ? " done" : "")}>
          <span>01</span> Lý thuyết &amp; Mẫu A/B
        </div>
        <div className={"phaseChip" + (notes.practiced ? " done" : "")}>
          <span>02</span> Thực hành trong DAW
        </div>
        <div className={"phaseChip" + (notes.reviewed ? " done" : "")}>
          <span>03</span> Tự nghe &amp; Đối chiếu
        </div>
      </div>
      <section className="lesson">
        <b>NGHE VÀ ĐỐI CHIẾU</b>
        <p>{lesson.listen}</p>
        <audio
          controls
          preload="none"
          aria-label="Mẫu nghe của bài"
          src={"/api/v1/" + url + "/audio"}
        />
        <a download={id + "-AB.wav"} href={"/api/v1/" + url + "/audio"}>
          Tải WAV
        </a>
        <details>
          <summary>Lý thuyết và ví dụ</summary>
          <p className="lessonCallout theory">{lesson.theory}</p>
          <p className="lessonCallout example">{lesson.example}</p>
          <p className="lessonCallout mistake">{lesson.mistake}</p>
        </details>
        <h3>{lesson.question}</h3>
        {lesson.options.map((choice) => (
          <button
            className="choice"
            key={choice}
            onClick={() => answer(choice)}
            disabled={busy}
          >
            {choice}
          </button>
        ))}
        {result && (
          <p
            role="status"
            className={"quizFeedback " + (result.correct ? "ok" : "retry")}
          >
            {result.correct ? "Đúng với tình huống này." : "Hãy nghe lại mẫu."}{" "}
            {result.explanation} Câu trả lời chỉ kiểm tra kiến thức của bài này.
          </p>
        )}
        {(lesson.review || result) && (
          <small>Lịch ôn · {result?.review || lesson.review}</small>
        )}
      </section>
      <section>
        <b>THỰC HÀNH NGOÀI ỨNG DỤNG</b>
        <p>{lesson.task}</p>
        <p>{lesson.criteria}</p>
        {steps.map(([key, label]) => (
          <label className="check" key={key}>
            <input
              type="checkbox"
              disabled={busy}
              checked={notes[key]}
              onChange={(e) => change({ [key]: e.target.checked })}
            />
            {label}
          </label>
        ))}
        <label>
          Ghi chú và tài liệu
          <textarea
            maxLength={4000}
            disabled={busy}
            value={notes.resources}
            onChange={(e) => change({ resources: e.target.value })}
          />
        </label>
        <label>
          Điều tôi nghe được
          <textarea
            maxLength={4000}
            disabled={busy}
            value={notes.evidence}
            onChange={(e) => change({ evidence: e.target.value })}
          />
        </label>
        <button className="cta" onClick={save} disabled={busy}>
          Lưu tiến độ
        </button>
        <p role="status">{status}</p>
        <small>Tự ghi nhận các bước không xác nhận thành thạo.</small>
      </section>
    </>
  );
}
