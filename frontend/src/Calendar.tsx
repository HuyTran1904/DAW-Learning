import { useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { CalendarStudy } from "./CalendarStudy";
import { request } from "./http";
import type { Calendar as Data, Plan, Target } from "./models";
const budgets = {
  total: "Tổng phút",
  piano: "Piano",
  it: "IT",
  vocal: "Thanh nhạc",
};
const targets = {
  minutes: "Phút Production",
  active: "Ngày thực học",
  ear: "Ngày luyện tai",
  quiz: "Ngày làm quiz",
  exports: "Ngày lưu bản xuất",
};
export function Calendar({ refresh }: { refresh: () => void }) {
  const [params, change] = useSearchParams();
  const selected = params.get("day") || "";
  return (
    <Month
      key={selected}
      selected={selected}
      choose={(day) => change({ day })}
      refresh={refresh}
    />
  );
}
function Month({
  selected,
  choose,
  refresh,
}: {
  selected: string;
  choose: (d: string) => void;
  refresh: () => void;
}) {
  const [data, set] = useState<Data>(),
    [status, say] = useState(""),
    [busy, wait] = useState(false);
  async function load() {
    set(await request<Data>("calendar?day=" + encodeURIComponent(selected)));
  }
  useEffect(() => {
    load().catch(() => say("Không mở được ngày này."));
  }, [selected]);
  if (!data)
    return status ? (
      <button onClick={() => choose("")}>{status} Về hôm nay</button>
    ) : (
      <p>Đang mở lịch…</p>
    );
  const day = data.selected;
  const current = data.month.find((row) => row.date === day)!;
  async function save(action: string, item: unknown) {
    wait(true);
    say("Đang lưu…");
    try {
      await request("calendar/" + action + "?day=" + day, "PUT", item);
      await load();
      refresh();
      say("Đã lưu thay đổi");
    } catch {
      say(
        "Chưa lưu. Kiểm tra quỹ phút, số phút đã gắn bài và thay đổi ở tab khác.",
      );
    } finally {
      wait(false);
    }
  }
  function values<T extends Plan | Target>(defaults: T, form: FormData) {
    return Object.fromEntries(
      Object.keys(defaults).map((k) => [
        k,
        k === "goal" ? form.get(k) : Number(form.get(k)),
      ]),
    );
  }
  return (
    <>
      <Link to="/progress">← Tiến độ</Link>
      <h1>Lịch học</h1>
      <fieldset disabled={busy} className="room">
        <label>
          Ngày tại Việt Nam
          <input
            type="date"
            min="1900-01-01"
            max="9998-12-31"
            value={day}
            onChange={(e) => {
              if (e.target.value) choose(e.target.value);
            }}
          />
        </label>
        <div className="tools">
          <button onClick={() => choose(data.today)}>Về hôm nay</button>
          <small>Tuần từ {data.week[0].date}</small>
        </div>
        <div className="calendar">
          {["T2", "T3", "T4", "T5", "T6", "T7", "CN"].map((k) => (
            <small key={k}>{k}</small>
          ))}
          {data.month.map((d, i) => {
            const mins = d.actual ?? 0;
            const heat =
              mins >= 60 ? 4 : mins >= 30 ? 3 : mins >= 15 ? 2 : mins > 0 ? 1 : 0;
            return (
              <button
                key={d.date}
                data-heat={heat}
                style={
                  !i
                    ? {
                        gridColumnStart:
                          ((new Date(d.date + "T12:00:00Z").getUTCDay() + 6) %
                            7) +
                          1,
                      }
                    : undefined
                }
                aria-current={day === d.date ? "date" : undefined}
                onClick={() => choose(d.date)}
              >
                {Number(d.date.slice(-2))}
                <small>{d.actual ?? "–"}</small>
              </button>
            );
          })}
        </div>
        <small>
          Dòng dưới là phút đã ghi. Dấu – là chưa ghi. Ngày ghi phút không tự
          tạo chuỗi.
        </small>
        <p role="status">{status}</p>
        <section>
          <h3>
            Tuần này · {data.week.reduce((n, d) => n + (d.actual || 0), 0)} phút
          </h3>
          <p>{data.plan.goal || "Chọn một mục tiêu nhỏ cho tuần này."}</p>
          {data.measures.map((m) => (
            <p key={m.label}>
              {m.label} · {m.recorded}/{m.target} · Còn khả dụng {m.available}
            </p>
          ))}
          <a download="weeks.csv" href={"/api/v1/calendar/csv?day=" + day}>
            Tải tổng kết 8 tuần
          </a>
        </section>
        <h3>Buổi học · {day}</h3><CalendarStudy day={day}/>
        {data.blocks.map((b, i) => (
          <Link className="row" key={i} to={"/learn/" + b.skill}>
            <div>
              {b.minutes} phút · {b.action}
              <br />
              <small>{b.reason}</small>
            </div>
          </Link>
        ))}
        {data.reviews.map((t) => (
          <Link to={"/practice/ear?topic=" + encodeURIComponent(t)} key={t}>
            Ôn luyện tai · {t}
          </Link>
        ))}
        <p>Thời gian tự luyện còn lại · {data.free} phút</p>
        {current.exports.map((v) => (
          <p key={v}>Đã xuất · {v}</p>
        ))}
        {day <= data.today && (
          <details>
            <summary>Nhật ký ngày</summary>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                const f = new FormData(e.currentTarget);
                void save("journal", {
                  actual: Number(f.get("actual")),
                  note: f.get("note"),
                  expected: current.actual,
                  expected_note: current.note,
                });
              }}
            >
              <label>
                Tổng phút đã học
                <input
                  type="number"
                  name="actual"
                  min={0}
                  max={1440}
                  required
                  defaultValue={current.actual ?? 0}
                />
              </label>
              <label>
                Ghi chú ngày
                <textarea
                  name="note"
                  maxLength={2000}
                  defaultValue={current.note}
                />
              </label>
              <button>Lưu nhật ký</button>
            </form>
          </details>
        )}
        <details>
          <summary>Quỹ thời gian và mục tiêu</summary>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void save(
                "plan",
                values(data.plan, new FormData(e.currentTarget)),
              );
            }}
          >
            {Object.entries(budgets).map(([key, label]) => (
              <label key={key}>
                {label}
                <input
                  type="number"
                  name={key}
                  min={0}
                  max={1440}
                  required
                  defaultValue={data.plan[key as keyof Plan]}
                />
              </label>
            ))}
            <label>
              Mục tiêu tuần
              <textarea
                name="goal"
                maxLength={500}
                defaultValue={data.plan.goal}
              />
            </label>
            <button>Lưu kế hoạch</button>
          </form>
        </details>
        <details>
          <summary>Chỉ tiêu tuần</summary>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              void save("target", {
                target: values(data.target, new FormData(e.currentTarget)),
                expected: data.target,
              });
            }}
          >
            {Object.entries(targets).map(([key, label]) => (
              <label key={key}>
                {label}
                <input
                  name={key}
                  type="number"
                  min={0}
                  max={key === "minutes" ? 10080 : 7}
                  required
                  defaultValue={data.target[key as keyof Target]}
                />
              </label>
            ))}
            <button>Lưu chỉ tiêu</button>
          </form>
        </details>
      </fieldset>
    </>
  );
}
