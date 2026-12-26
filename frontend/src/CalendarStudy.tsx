import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { last } from "./studyMemory";
import { request } from "./http";
import type { RecordEntry } from "./models";
import { localDate, localDay, reviewDates } from "./studyReview";
import { root } from "./studyLabels";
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
