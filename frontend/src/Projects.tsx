import { Link } from "react-router-dom";
import { useState, useEffect } from "react";
import { request } from "./http";
import type { Catalog, Profile, Receipt, Syllabus, Lesson } from "./models";
import { saveBlob } from "./song";

export function Course({
  lessons,
  refresh,
}: {
  lessons: Lesson[];
  refresh: () => void;
}) {
  const [rows, set] = useState<Syllabus[]>([]),
    [status, say] = useState(""),
    [file, choose] = useState<File>();
  function load() {
    request<Syllabus[]>("course")
      .then(set)
      .catch(() => say("Không mở được đề cương"));
  }
  useEffect(load, []);
  async function apply() {
    if (
      !file ||
      !confirm("Các bài cùng tên sẽ được cập nhật. Nhập đề cương này?")
    )
      return;
    try {
      const result = await fetch("/api/v1/course", {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
      });
      if (!result.ok) throw Error();
      say("Đã nhập " + (await result.json()) + " bài");
      load();
      refresh();
    } catch {
      say("Không nhập được. Kiểm tra tiêu đề, tên bài, mã kỹ năng và ngày.");
    }
  }
  return (
    <>
      <Link to="/learn">← Học tập</Link>
      <h1>Giáo trình của tôi</h1>
      {!rows.length && (
        <p>Nhập đề cương của bạn để ghép từng bài với giáo trình.</p>
      )}
      {rows.map((r) => (
        <section key={r.lesson}>
          <h3>{r.lesson}</h3>
          <p>{r.resource}</p>
          <small>{r.due && "Hạn học · " + r.due}</small>
          <Link to={"/learn/" + r.skill}>
            Mở bài · {lessons.find((l) => l.id === r.skill)?.title}
          </Link>
        </section>
      ))}
      <details>
        <summary>Nâng cao · Nhập CSV</summary>
        <p>
          UTF-8, 1–500 dòng, tối đa 4 MiB. Mỗi tên bài chỉ xuất hiện một lần.
          Hạn học dạng YYYY-MM-DD hoặc để trống.
        </p>
        <code>lesson,skill,resource,due</code>
        <label>
          Tệp đề cương
          <input
            type="file"
            accept=".csv"
            onChange={(e) => choose(e.target.files?.[0])}
          />
        </label>
        <button disabled={!file} onClick={apply}>
          Nhập đề cương
        </button>
        <p role="status">{status}</p>
        <details>
          <summary>Mã kỹ năng</summary>
          {lessons.map((l) => (
            <p key={l.id}>
              {l.id} · {l.title}
            </p>
          ))}
        </details>
      </details>
    </>
  );
}

export function Portfolio() {
  const [catalog, set] = useState<Catalog>(),
    [active, select] = useState(""),
    [status, say] = useState("");
  useEffect(() => {
    request<Catalog>("portfolio")
      .then(set)
      .catch(() => say("Không đọc được hồ sơ"));
  }, []);
  if (!catalog) return <p>{status || "Đang mở Portfolio…"}</p>;
  const item = catalog.items.find((i) => i.project === active);
  const p = item?.profile;
  async function save(f: FormData) {
    const fields = Object.fromEntries(f);
    const project = String(fields.project).trim();
    delete fields.project;
    try {
      const value = await request<Catalog>("portfolio", "PUT", {
        project,
        profile: { ...fields, bpm: fields.bpm ? Number(fields.bpm) : null },
        expected: p ?? null,
      });
      set(value);
      select(project);
      say("Đã lưu hồ sơ");
    } catch (e) {
      say(
        e instanceof Error && e.message === "conflict"
          ? "Hồ sơ trùng hoặc vừa thay đổi. Mở lại để kiểm tra."
          : "Không lưu được hồ sơ. Kiểm tra các trường.",
      );
    }
  }
  return (
    <>
      <Link to="/studio">← Studio</Link>
      <h1>Portfolio</h1>
      <div className="workLinks">
        <Link to="/learn/demo">Demo 60–90 giây</Link>
        <Link to="/learn/brief">Phối cho ca sĩ · Mô phỏng</Link>
        <Link to="/studio/free">Hợp tác miễn phí · Tự khai</Link>
        <Link to="/studio/paid">Việc trả phí · Tự khai</Link>
      </div>
      <Link to="/learn/self">Hồ sơ sản phẩm tự làm · mở sổ</Link>
      <label>
        Hồ sơ dự án
        <select
          value={active}
          onChange={(e) => {
            select(e.target.value);
            say("");
          }}
        >
          <option value="">Tạo hồ sơ mới</option>
          {catalog.items.map((i) => (
            <option key={i.project}>{i.project}</option>
          ))}
        </select>
      </label>
      <form
        key={active}
        onSubmit={(e) => {
          e.preventDefault();
          void save(new FormData(e.currentTarget));
        }}
      >
        <label>
          Tên dự án
          <input
            name="project"
            maxLength={100}
            required
            readOnly={!!active}
            defaultValue={active}
          />
        </label>
        <label>
          Loại dự án
          <select name="kind" defaultValue={p?.kind}>
            {catalog.kinds.map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
        </label>
        <label>
          Trạng thái
          <select name="status" defaultValue={p?.status}>
            {catalog.statuses.map((k) => (
              <option key={k}>{k}</option>
            ))}
          </select>
        </label>
        <label>
          BPM
          <input
            type="number"
            name="bpm"
            min={0.01}
            max={999}
            step="any"
            defaultValue={p?.bpm ?? ""}
          />
        </label>
        {Object.entries({
          genre: "Thể loại",
          musical_key: "Tông",
          objective: "Mục tiêu",
          references: "Tham chiếu",
          files: "Danh sách tệp",
          reflection: "Tự nhận xét",
        }).map(([k, v]) => (
          <label key={k}>
            {v}
            <textarea
              name={k}
              maxLength={4000}
              defaultValue={p?.[k as keyof Profile] ?? ""}
            />
          </label>
        ))}
        <button className="cta">Lưu hồ sơ</button>
        <p role="status">{status}</p>
      </form>
      {active && <Delivery key={active} project={active} />}
    </>
  );
}

function Delivery({ project }: { project: string }) {
  const [status, say] = useState("");
  async function process(f: FormData) {
    const file = f.get("audio") as File,
      sheet = f.get("sheet") as File;
    try {
      if (!file.size || file.size > 32 * 1024 ** 2 || sheet.size > 65536)
        throw Error();
      f.delete("audio");
      f.delete("sheet");
      const head = new Blob([
        JSON.stringify({
          ...Object.fromEntries(f),
          project,
          name: file.name,
          document: sheet.size ? await sheet.text() : "",
        }),
      ]);
      const result = await fetch("/api/v1/delivery?split=" + head.size, {
        method: "POST",
        body: new Blob([head, file]),
        headers: { "x-classroom": "1" },
      });
      if (!result.ok) throw Error();
      const doc: Receipt = await result.json();
      if (sheet.size) {
        const label = JSON.parse(doc.document).project;
        say(
          (label === project ? "" : "Khác dự án. ") +
            (doc.differences.length
              ? "Khác trường · " + doc.differences.join(", ")
              : "Tệp khớp phiếu. Kiểm tra thêm quyền sử dụng."),
        );
      } else {
        saveBlob(
          new Blob([doc.document], { type: "application/json" }),
          "delivery.json",
        );
        say("Đã tạo phiếu bàn giao");
      }
    } catch {
      say(
        "Kiểm tra âm thanh, giới hạn tệp và các trường bắt buộc khi tạo phiếu.",
      );
    }
  }
  return (
    <details>
      <summary>Phiếu bàn giao</summary>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void process(new FormData(e.currentTarget));
        }}
      >
        <p>
          Chọn âm thanh và điền bốn trường để tạo phiếu. Để kiểm tra phiếu đã
          có, chọn thêm JSON. Chỉ giữ tệp trong phiên.
        </p>
        <label>
          Âm thanh tối đa 32 MiB
          <input required type="file" name="audio" accept=".wav,.flac,.mp3" />
        </label>
        {Object.entries({
          version: "Phiên bản",
          credits: "Ghi công",
          sources: "Nguồn âm thanh",
          reviewer: "Người duyệt",
        }).map(([k, v]) => (
          <label key={k}>
            {v}
            <input name={k} maxLength={2000} />
          </label>
        ))}
        <label>
          Phiếu JSON cần kiểm tra
          <input name="sheet" type="file" accept=".json" />
        </label>
        <button>Tạo hoặc kiểm tra phiếu</button>
        <p>{status}</p>
      </form>
    </details>
  );
}
