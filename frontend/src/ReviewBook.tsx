import { useState } from "react";
import { Link } from "react-router-dom";
import type { Lesson, ReviewMetric } from "./models";
import {
  capacity,
  compareMetric,
  dayOf,
  displayValue,
  measures,
  nextLesson,
  type Entry,
} from "./submissionMetrics";

export function MetricCard({
  metric,
  history,
  add,
}: {
  metric: ReviewMetric;
  history: Entry[];
  add: (row: Entry) => void;
}) {
  const [stamp, mark] = useState<number>();
  const recorded = history.some(
    (r) => r.date === stamp && r.target === metric.target,
  );
  const m = measures[metric.kind];
  return (
    <div className="measureCard">
      <small>{m.title}</small>
      <strong>{displayValue(metric)}</strong>
      <span>
        {metric.setup} · {metric.used}/{metric.total} mốc
        {metric.extra ? " · " + metric.extra + " nốt dư" : ""}
      </span>
      <Comparison
        metric={metric}
        history={recorded ? history.filter((r) => r.date !== stamp) : history}
      />
      <p>{m.check}</p>
      <button
        type="button"
        disabled={recorded || history.length >= capacity}
        onClick={() => {
          let date = Date.now();
          while (history.some((r) => r.date === date)) date++;
          add({ ...metric, note: "", date });
          mark(date);
        }}
      >
        {recorded ? "Đã thêm vào nhật ký phiên" : "Ghi lần đo vào nhật ký"}
      </button>
      <small aria-live="polite">
        {history.length >= capacity
          ? "Nhật ký đầy. Sao lưu rồi xóa bớt lần đo."
          : "Ghi thiết lập, số đo và mã đối chiếu vào phiên. Để giữ qua lần sau, đặt hồ sơ trước khi nộp rồi bấm Lưu sau khi ghi."}
      </small>
    </div>
  );
}

function Comparison({
  metric,
  history,
}: {
  metric: ReviewMetric;
  history: Entry[];
}) {
  const related = history.filter((r) => r.kind === metric.kind);
  if (!related.length) return null;
  const last = related.find((r) => r.target === metric.target);
  const delta = last && compareMetric(metric, last);
  if (!last || delta === undefined)
    return (
      <small>
        {last
          ? "Cần đủ các mốc, không có nốt dư để so hai lượt."
          : "Chưa có lần đo cùng thiết lập và mốc đích."}
      </small>
    );
  const sign = delta > 0 ? "+" : "";
  return (
    <p>
      So với {dayOf(last.date)} · {displayValue(last)} → {displayValue(metric)}{" "}
      <b>
        ({sign}
        {displayValue(metric, delta)})
      </b>
      . Chỉ đối chiếu khi cùng bài và cùng mục tiêu nghe.
    </p>
  );
}

export function ReviewBook({
  entries,
  lessons,
  update,
  plan,
}: {
  entries: Entry[];
  lessons: Lesson[];
  update: (rows: Entry[]) => void;
  plan: (task: string) => void;
}) {
  const [filter, select] = useState("");
  const [planned, setPlanned] = useState("");
  const options = Array.from(new Set(entries.map((e) => e.kind)));
  const kind = options.find((k) => k === filter);
  const rows = entries.filter((r) => !kind || r.kind === kind);
  const current = rows[0];
  const lesson = current && nextLesson(lessons, current.kind);
  const days = new Set(rows.map((r) => dayOf(r.date))).size;
  if (!current) return null;
  return (
    <details className="reviewBook">
      <summary>Nhật ký bài nộp · {entries.length} lần đo</summary>
      <div className="tools">
        <label>
          Lọc bài nộp{" "}
          <select value={kind ?? ""} onChange={(e) => select(e.target.value)}>
            <option value="">Tất cả kỹ năng</option>
            {options.map((k) => (
              <option key={k} value={k}>
                {measures[k].name}
              </option>
            ))}
          </select>
        </label>
        <b>
          {days} ngày luyện · {rows.length} lần đo
        </b>
      </div>
      <small>
        Không cộng XP hoặc xác nhận thành thạo. So sánh dựa trên thiết lập, chưa
        xác nhận hai tệp cùng bài. Bấm Lưu trong Ghi nhớ trên máy sau khi sửa.
      </small>
      {lesson && (
        <div className="reviewPath">
          <small>
            Gợi ý từ lộ trình trên máy · {lesson.steps}/3 bước
            {lesson.due ? " · đến hạn ôn" : ""}
          </small>
          <Link to={"/learn/" + lesson.id}>
            {lesson.id === measures[current.kind].skill
              ? "Bài liên quan"
              : "Nền tảng cần ôn"}{" "}
            · {lesson.title}
          </Link>
          <span>{lesson.objective}</span>
        </div>
      )}
      <div className="tools">
        <button
          onClick={() => {
            const task =
              dayOf(Date.now() + 86400000) +
              " · " +
              measures[current.kind].name +
              " · " +
              measures[current.kind].check;
            plan(task);
            setPlanned(task);
          }}
        >
          Hẹn luyện lại ngày mai
        </button>
        <small aria-live="polite">
          {planned && "Đã điền bài ôn · " + planned}
        </small>
      </div>
      {rows.map((row, index) => {
        const m = measures[row.kind];
        const label =
          dayOf(row.date) +
          " · " +
          new Date(row.date).toLocaleTimeString("vi-VN", {
            timeZone: "Asia/Ho_Chi_Minh",
          });
        return (
          <div key={row.date + "-" + index} className="measureCard">
            <small>
              {m.name} · {label}
            </small>
            <strong>
              {m.title} · {displayValue(row)}
            </strong>
            <span>
              {row.setup} · {row.used}/{row.total} mốc
              {row.extra ? " · " + row.extra + " nốt dư" : ""}
            </span>
            <Comparison metric={row} history={rows.slice(index + 1)} />
            <small>{m.check}</small>
            <div className="tools">
              <label>
                Điều nghe được
                <input
                  maxLength={100}
                  value={row.note}
                  placeholder="Ghi điều muốn giữ hoặc sửa"
                  onChange={(e) =>
                    update(
                      entries.map((x) =>
                        x === row ? { ...x, note: e.target.value } : x,
                      ),
                    )
                  }
                />
              </label>
              <button
                aria-label={"Bỏ lần đo " + label}
                onClick={() => update(entries.filter((x) => x !== row))}
              >
                Bỏ lần đo
              </button>
            </div>
          </div>
        );
      })}
    </details>
  );
}
