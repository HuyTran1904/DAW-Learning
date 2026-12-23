import { useEffect, useRef, useState } from "react";
import { BookOpenCheck, Headphones, X } from "lucide-react";
import type { StudyCard } from "./models";
import { nextPractice, progressSummary, type ReviewItem } from "./reviewSchedule";
import { examplePrompt } from "./reviewExample";
import { loadStudyCards } from "./studyCards";

export function RecallPanel({ item, close, choose }: {
  item: ReviewItem;
  close: () => void;
  choose: (card: StudyCard) => void;
}) {
  const prompt = examplePrompt(item.name, item.example);
  const panel = useRef<HTMLElement>(null);
  const [request, retry] = useState(0);
  const [result, show] = useState<StudyCard | "error" | "missing">();
  useEffect(() => {
    panel.current?.focus({ preventScroll: true });
    panel.current?.scrollIntoView({ block: "nearest" });
    const controller = new AbortController();
    const timeout = setTimeout(() => {
      controller.abort();
      show("error");
    }, 15000);
    // Resolve the saved key against the current public catalog. Never send
    // the saved title, profile, attachment, or an answer from a backup.
    loadStudyCards(controller.signal).then((cards) => {
      if (controller.signal.aborted) return;
      const matches = cards.filter((c) => c.topic === item.topic);
      show(matches.length === 1 ? matches[0] : "missing");
    }).catch(() => {
      if (!controller.signal.aborted) show("error");
    }).finally(() => clearTimeout(timeout));
    return () => {
      clearTimeout(timeout);
      controller.abort();
    };
  }, [item.topic, request]);

  return (
    <section ref={panel} className="recallPanel" tabIndex={-1} aria-label="Tự ôn trước khi xem lời giải">
      <div className="recallHeader">
        <BookOpenCheck size={19} aria-hidden="true" />
        <strong>Tự ôn · 5 phút</strong>
        <button type="button" aria-label="Đóng bài ôn" onClick={close}><X size={17} /></button>
      </div>
      <div aria-live="polite">
        {!result ? <p>Đang kiểm tra nguồn bài học…</p> :
          result === "error" ? (
            <>
              <p>Chưa tải được bài ôn. Lịch của bạn vẫn được giữ.</p>
              <button type="button" onClick={() => { show(undefined); retry(n => n + 1); }}>Thử tải lại</button>
            </>
          ) : result === "missing" ? (
            <p>Bài này không còn trong thư viện hiện tại. Hãy chọn một bài khác trong Tìm bài học.</p>
          ) : (
            <>
              <small>{[result.daw || result.group, prompt ? "Ví dụ bạn đã luyện" : result.section].join(" · ")}</small>
              <h3>{prompt || result.prompt}</h3>
              {item.days.length > 1 && (
                <ol className="reviewDays" aria-label="Hai ngày tự đánh giá gần nhất">
                  {item.days.slice(0, 2).reverse().map(day => (
                    <li key={day.date} className={day.repeat ? "retry" : "checked"}>
                      <time dateTime={new Date(day.date).toISOString()}>{new Date(day.date).toLocaleDateString("vi-VN")}</time>
                      {day.repeat ? "Cần tập lại" : "Đã tự kiểm tra"}
                    </li>
                  ))}
                </ol>
              )}
              <p>{prompt ? "Thử trả lời trước. Sau đó mở hướng dẫn, nghe hai mẫu và kiểm tra dự đoán của bạn."
                : item.days.length > 1 ? nextPractice(item) : item.latestRepeat
                ? "Nhớ lại chỗ bạn từng vướng. Thử một thay đổi trên bản sao rồi nghe lại cùng đoạn."
                : "Thử trả lời bằng lời của bạn rồi làm lại trên một đoạn nhạc khác."}</p>
              <div className="tools">
                <button className="cta" type="button" onClick={() => choose(result)}>Đối chiếu hướng dẫn</button>
                {(result.listening || prompt) && <small><Headphones size={15} aria-hidden="true" /> Có mẫu A/B sau khi đối chiếu</small>}
              </div>
            </>
          )}
      </div>
    </section>
  );
}

export function PracticeComparison({ item }: { item: ReviewItem }) {
  const [open, toggle] = useState(false);
  return (
    <>
      <button type="button" aria-label={"So sánh hai ngày · " + item.label}
        aria-expanded={open} onClick={() => toggle(value => !value)}>
        {open ? "Thu gọn" : "So sánh hai ngày"}
      </button>
      {open && <p role="status" className="selfComparison">{progressSummary(item)}</p>}
    </>
  );
}
