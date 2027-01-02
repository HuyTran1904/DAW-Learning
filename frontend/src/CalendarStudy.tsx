import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, ChevronRight } from "lucide-react";
import { selected, jobs } from "./work16";
import { repeats } from "./practice17";
import type { RecordEntry, WorkLog } from "./models";
import { last } from "./studyMemory";
import { request } from "./http";
import { localDate, localDay, reviewDates } from "./studyReview";
import { root } from "./studyLabels";

export function CalendarStudy({ day }: { day: string }) {
  const [work, show] = useState<WorkLog>();
  const [rows, load] = useState<RecordEntry[]>([]);
  const [failed, fail] = useState(false);
  const [open, setOpen] = useState(false);
  const [book] = useState(() => last().book);

  useEffect(() => {
    const key = selected();
    let current = true;
    if (key)
      request<WorkLog>("projects16/read", "POST", key)
        .then((log) => {
          if (current) show(log);
        })
        .catch(() => {
          if (current) fail(true);
        });
    return () => {
      current = false;
    };
  }, []);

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

  const workRepeats = work
    ? repeats(work).filter((t) => localDay(t.at) === day)
    : [];

  return (
    <div
      className={
        "calStudyAccordion calmSubpanel" + (open ? " isOpen" : "")
      }
    >
      <button
        type="button"
        className="calAccordionTrigger calStudyTrigger"
        aria-expanded={open}
        onClick={() => setOpen((prev) => !prev)}
      >
        <span className="calAccordionLeft">
          <ChevronRight
            size={14}
            className="calAccordionChevron"
            aria-hidden="true"
          />
          <span className="calAccordionTitle">
            Tự làm nhạc · {due.length} bài ôn đến ngày này
          </span>
        </span>
        <span className="calStudyTag">350 bài</span>
      </button>

      <div className="calAccordionPanel">
        <div className="calAccordionInner calStudyBody">
          {failed && (
            <p className="calStudyMuted">Chưa đọc được sổ gần nhất.</p>
          )}
          {book && (
            <p className="calStudyMeta">
              {book.profile} / {book.project} · lịch UTC+7 · tự kiểm
            </p>
          )}
          {due.length === 0 && workRepeats.length === 0 && (
            <p className="calStudyMuted">
              Chưa có bài tự học nào đến hạn ôn vào ngày {day}.
            </p>
          )}
          {due.map((r) => (
            <div key={r.entry.unit + r.challenge} className="calStudyRow">
              <Link className="calStudyLink" to={root + "/" + r.entry.unit}>
                <span>
                  Làm đề mới · {r.entry.unit} · {r.label}
                </span>
                <ArrowRight size={12} aria-hidden="true" />
              </Link>
              <small>từ {localDate(r.at)}</small>
            </div>
          ))}
          {work &&
            workRepeats.map((t) => (
              <div key={t.label} className="calStudyRow">
                <Link
                  className="calStudyLink"
                  to={jobs[work.key.kind].url}
                  state={{ workKey: work.key }}
                >
                  <span>
                    Đề thử lại · {work.key.project} · {t.label}
                  </span>
                  <ArrowRight size={12} aria-hidden="true" />
                </Link>
                <small>
                  {localDate(t.at)} · {t.task} Chỉ nhắc lịch, không tính thêm
                  lượt.
                </small>
              </div>
            ))}
          <Link className="calStudyFooterLink" to={root}>
            <span>Mở sổ và chọn bài khác</span>
            <ArrowRight size={12} aria-hidden="true" />
          </Link>
        </div>
      </div>
    </div>
  );
}
