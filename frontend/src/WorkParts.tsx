import { useState } from "react";
import { Link } from "react-router-dom";
import type { Catalog } from "./models";
import { request } from "./http";
import { answers, bookOf, jobs, withFields, type Desk } from "./work16";

export type FieldList = [string, string, string[]?][];
export function LegacyLink({ desk }: { desk: Desk }) {
  const [names, list] = useState<string[]>();
  const [selected, pick] = useState("");
  const [error, say] = useState("");
  const current = answers(desk.data).legacy;
  async function load() {
    say("");
    try {
      const catalog = await request<Catalog>("portfolio");
      list(catalog.items.map((row) => row.project));
    } catch {
      say("Không đọc được Portfolio. Kiểm tra kết nối và thử lại.");
    }
  }
  if (current)
    return (
      <div className="workBar">
        <span>Đã liên kết · {current}</span>
        <button
          onClick={() => desk.change(withFields(desk.data, { legacy: "" }))}
        >
          Gỡ liên kết trong nháp
        </button>
      </div>
    );
  return (
    <div>
      <button onClick={() => void load()}>Chọn hồ sơ từ Portfolio</button>
      {error && <span role="alert">{error}</span>}
      {names &&
        (!names.length ? (
          <p>Chưa có hồ sơ trong Portfolio. Bạn có thể làm tiếp với sổ này.</p>
        ) : (
          <div className="workBar">
            <label>
              Hồ sơ cũ cần liên kết
              <select value={selected} onChange={(e) => pick(e.target.value)}>
                <option value="">Chọn thủ công</option>
                {names.map((name) => (
                  <option key={name}>{name}</option>
                ))}
              </select>
            </label>
            <button
              disabled={!selected}
              onClick={() =>
                desk.change(withFields(desk.data, { legacy: selected }))
              }
            >
              Xác nhận liên kết
            </button>
            <small>
              Chỉ lưu tên tham chiếu khi lưu phiên bản. Hồ sơ cũ và tiến độ được
              giữ riêng.
            </small>
          </div>
        ))}
    </div>
  );
}
export function Fields({ desk, items }: { desk: Desk; items: FieldList }) {
  const v = answers(desk.data);
  return (
    <div className="workFields">
      {items.map(([key, label, options]) => {
        const props = {
          value: v[key] ?? "",
          onChange: (
            ev: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
          ) => desk.change(withFields(desk.data, { [key]: ev.target.value })),
        };
        return (
          <label key={key}>
            {label}
            {options ? (
              <select {...props}>
                <option value="">Chưa chọn</option>
                {options.map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
            ) : (
              <input maxLength={700} {...props} />
            )}
          </label>
        );
      })}
    </div>
  );
}

export function LessonLink({ desk, id }: { desk: Desk; id: string }) {
  const key = desk.log?.key;
  return (
    <Link
      to={"/learn/self/" + id}
      state={
        key && { resumeStudy: true, book: bookOf(key), fromWork: key.kind }
      }
    >
      Mở bài {id}
      {key ? " · " + key.project : " độc lập"}
    </Link>
  );
}

export function Steps({ desk }: { desk: Desk }) {
  const { data, log, change } = desk;
  if (!log) return null;
  return (
    <nav className="workSteps" aria-label="Các bước dự án">
      {jobs[log.key.kind].steps.map((s, i) => (
        <button
          key={s}
          disabled={desk.busy || (desk.reading&&!desk.deliveryBusy)}
          aria-current={data.stage === i ? "step" : undefined}
          onClick={() => {
            if (data.stage !== i) change({ ...data, stage: i });
          }}
        >
          {i + 1} · {s}
        </button>
      ))}
    </nav>
  );
}

export { Waves } from "./ListeningRoom";
