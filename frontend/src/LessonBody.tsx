import { useEffect, useState, type ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, Check } from "lucide-react";
import { request } from "./http";
import { LessonAudioBar } from "./LessonAudioBar";
import type { Detail, Lesson, Notes, Explanation } from "./models";

const STEPS = [
  ["studied", "Tôi đã học phần lý thuyết"],
  ["practiced", "Tôi đã làm bài trong DAW"],
  ["reviewed", "Tôi đã tự nghe và đối chiếu"],
] as const;

export function LessonBody({
  id,
  refresh,
  lessonMeta,
  nextLesson,
  prereqs,
  quickAction,
  journalSlot,
}: {
  id: string;
  refresh: () => void;
  lessonMeta?: Lesson;
  nextLesson?: Lesson;
  prereqs?: Lesson[];
  quickAction?: ReactNode;
  journalSlot?: ReactNode;
}) {
  const navigate = useNavigate();
  const [lesson, set] = useState<Detail>();
  const [status, say] = useState("");
  const [result, show] = useState<Explanation>();
  const [chosen, setChosen] = useState<string>("");
  const [busy, wait] = useState(false);
  const url = "lessons/" + id;

  function load() {
    request<Detail>(url)
      .then(set)
      .catch(() => say("Không tải được bài"));
  }
  useEffect(load, [url]);

  if (!lesson) {
    return (
      <div className="calmLessonLoading">
        {status ? (
          <button type="button" className="calmSecondaryBtn" onClick={load}>
            {status} · Thử lại
          </button>
        ) : (
          <p>Đang mở bài…</p>
        )}
      </div>
    );
  }

  const { notes } = lesson;
  const doneCount =
    Number(notes.studied) + Number(notes.practiced) + Number(notes.reviewed);

  async function save(advanceNext = false) {
    if (!lesson) return;
    wait(true);
    say("Đang lưu…");
    try {
      const saved = await request<Notes>(url, "PUT", notes);
      set({ ...lesson, notes: saved });
      say("Đã lưu tiến độ");
      refresh();
      if (advanceNext && nextLesson) {
        navigate("/learn/" + nextLesson.id);
      }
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
    setChosen(choice);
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
    <div className="calmLessonSplit">
      {/* Left/Center Open Reading Column (max-width: 760px, clean hairline dividers) */}
      <article className="calmReadingPane">
        <div className="calmReadingInner">
          {/* 1. Mục tiêu & Ngữ cảnh */}
          <section className="calmReadingSection">
            <div className="calmSectionMeta">
              <span className="calmSectionIndex studioMono">01</span>
              <span className="calmSectionLabel">MỤC TIÊU BÀI HỌC</span>
              {lessonMeta && (
                <span className="calmDurationTag studioMono">
                  {lessonMeta.minutes} PHÚT
                </span>
              )}
            </div>

            {lessonMeta && (
              <p className="calmLeadObjective">{lessonMeta.objective}</p>
            )}

            <div className="calmQuickLinksRow">
              {quickAction}
              <Link className="calmGhostAction" to={"/learn/self/" + id}>
                Thực hành độc lập trên FL Studio →
              </Link>
            </div>

            {prereqs && prereqs.length > 0 && (
              <div className="calmPrereqStrip">
                <span className="calmMutedMeta">Bài nền:</span>
                {prereqs.map((pre) => (
                  <Link
                    key={pre.id}
                    className="row calmPrereqLink"
                    to={"/learn/" + pre.id}
                  >
                    {pre.title}
                  </Link>
                ))}
              </div>
            )}
          </section>

          {/* 2. Nghe so sánh mẫu */}
          <section className="calmReadingSection lesson">
            <div className="calmSectionMeta">
              <span className="calmSectionIndex studioMono">02</span>
              <span className="calmSectionLabel">NGHE SO SÁNH MẪU A/B</span>
            </div>

            <p className="calmBodyCopy">{lesson.listen}</p>

            <LessonAudioBar
              src={"/api/v1/" + url + "/audio"}
              downloadName={id + "-AB.wav"}
              label="Mẫu nghe của bài"
            />

            <details className="calmTheoryDisclosure">
              <summary>Lý thuyết, ví dụ và lỗi thường gặp</summary>
              <div className="calmTheoryBody">
                <p className="lessonCallout theory">
                  <strong>Nguyên lý:</strong> {lesson.theory}
                </p>
                <p className="lessonCallout example">
                  <strong>Ví dụ:</strong> {lesson.example}
                </p>
                <p className="lessonCallout mistake">
                  <strong>Lỗi thường gặp:</strong> {lesson.mistake}
                </p>
              </div>
            </details>
          </section>

          {/* 3. Thao tác trong FL Studio */}
          <section className="calmReadingSection">
            <div className="calmSectionMeta">
              <span className="calmSectionIndex studioMono">03</span>
              <span className="calmSectionLabel">THAO TÁC TRONG FL STUDIO</span>
            </div>
            <p className="calmBodyCopy">{lesson.task}</p>
            <p className="calmCriteriaLine">
              <strong>Tiêu chí tự kiểm:</strong> {lesson.criteria}
            </p>
            {lessonMeta?.reason && (
              <p className="calmMutedNote">{lessonMeta.reason}</p>
            )}
          </section>

          {/* 4. Tự kiểm tra kiến thức */}
          <section className="calmReadingSection">
            <div className="calmSectionMeta">
              <span className="calmSectionIndex studioMono">04</span>
              <span className="calmSectionLabel">TỰ KIỂM TRA NHANH</span>
              {(lesson.review || result) && (
                <small className="calmReviewChip studioMono">
                  Lịch ôn · {result?.review || lesson.review}
                </small>
              )}
            </div>

            <h3 className="calmQuizQuestion">{lesson.question}</h3>

            <div className="calmChoiceGrid">
              {lesson.options.map((choice, idx) => {
                const isPicked = chosen === choice;
                const stateCls =
                  result && isPicked
                    ? result.correct
                      ? " isCorrect"
                      : " isWrong"
                    : "";
                return (
                  <button
                    type="button"
                    className={"choice calmChoiceBtn" + stateCls}
                    key={choice}
                    onClick={() => void answer(choice)}
                    disabled={busy}
                  >
                    <span className="calmChoiceKey studioMono" aria-hidden="true">
                      {String.fromCharCode(65 + idx)}
                    </span>
                    <span className="calmChoiceText">{choice}</span>
                  </button>
                );
              })}
            </div>

            {result && (
              <p
                role="status"
                className={
                  "quizFeedback calmQuizFeedback " +
                  (result.correct ? "ok" : "retry")
                }
              >
                <strong>
                  {result.correct
                    ? "Đúng với tình huống này."
                    : "Hãy nghe lại mẫu."}
                </strong>{" "}
                {result.explanation} Câu trả lời chỉ kiểm tra kiến thức của bài
                này.
              </p>
            )}
          </section>
        </div>
      </article>

      {/* Fixed Right Practice & Self-Check Dock (~320px) */}
      <aside
        className="calmPracticeDock"
        aria-label="Bảng thực hành và tự kiểm"
      >
        <div className="calmDockScroll">
          <div className="calmDockHead">
            <span className="calmDockEyebrow">THỰC HÀNH &amp; TỰ KIỂM</span>
            <strong className="calmDockProgress studioMono">
              {doneCount}/3 bước
            </strong>
          </div>

          <div className="calmDockProgressTrack" aria-hidden="true">
            {[0, 1, 2].map((i) => (
              <span
                key={i}
                className={"calmDockSeg" + (doneCount > i ? " done" : "")}
              />
            ))}
          </div>

          <div className="calmChecklistGroup">
            {STEPS.map(([key, label]) => (
              <label
                className={"check calmCheckRow" + (notes[key] ? " isChecked" : "")}
                key={key}
              >
                <input
                  type="checkbox"
                  disabled={busy}
                  checked={notes[key]}
                  onChange={(e) => change({ [key]: e.target.checked })}
                />
                <span className="calmCheckVisual" aria-hidden="true">
                  {notes[key] && <Check />}
                </span>
                <span className="calmCheckLabel">{label}</span>
              </label>
            ))}
          </div>

          <div className="calmNotesGroup">
            <label className="calmFieldLabel">
              <span>Ghi chú và tài liệu</span>
              <textarea
                rows={3}
                maxLength={4000}
                disabled={busy}
                placeholder="Ghi ngắn mốc thời gian, plugin hoặc cài đặt đã thử…"
                value={notes.resources}
                onChange={(e) => change({ resources: e.target.value })}
              />
            </label>

            <label className="calmFieldLabel">
              <span>Điều tôi nghe được</span>
              <textarea
                rows={3}
                maxLength={4000}
                disabled={busy}
                placeholder="Mô tả thay đổi nghe thấy trước và sau khi chỉnh…"
                value={notes.evidence}
                onChange={(e) => change({ evidence: e.target.value })}
              />
            </label>
          </div>

          {journalSlot && <div className="calmDockJournal">{journalSlot}</div>}

          <div className="calmDockActions">
            <button
              type="button"
              className="calmSaveBtn"
              onClick={() => void save(false)}
              disabled={busy}
            >
              Lưu tiến độ
            </button>

            {nextLesson && (
              <button
                type="button"
                className="calmNextLessonBtn"
                onClick={() => void save(true)}
                disabled={busy}
              >
                <span>Hoàn thành &amp; sang bài tiếp</span>
                <ArrowRight aria-hidden="true" />
              </button>
            )}
          </div>

          {status && (
            <p className="calmDockStatus" role="status">
              {status}
            </p>
          )}
          <small className="calmDockDisclaimer">
            Tự ghi nhận các bước không xác nhận thành thạo.
          </small>
        </div>
      </aside>
    </div>
  );
}
