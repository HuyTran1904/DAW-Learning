import { useState } from "react";

type LocalEntry = { path: string; size: number };
type Props = { saved: string; save: (value: string) => void };

export function comparePaths(list: string, entries: LocalEntry[]) {
  const problems: string[] = [];
  function index(lines: string[], origin: string) {
    const result = new Map<string, string>();
    for (const raw of lines) {
      const path = raw.normalize("NFC").replaceAll("\\", "/");
      if (
        path
          .split("/")
          .some(
            (p) =>
              !p ||
              p === "." ||
              p === ".." ||
              p !== p.trim() ||
              p.endsWith(".") ||
              /[<>:"|?*\x00-\x1f]/.test(p),
          )
      ) {
        problems.push(origin + " · đường dẫn không hợp lệ · " + path);
        continue;
      }
      const key = path.toLowerCase();
      if (result.has(key))
        problems.push(origin + " · trùng đường dẫn · " + path);
      else result.set(key, path);
    }
    return result;
  }
  const expected = index(
    list.split(/\r?\n/).filter((s) => s.trim()),
    "Bảng kê",
  );
  const actual = index(
    entries.map((f) => f.path),
    "Bản sao",
  );
  if (!expected.size) problems.push("Chưa có đường dẫn hợp lệ trong bảng kê.");
  if (!entries.length) problems.push("Chưa có tệp để kiểm.");
  for (const [key, path] of expected) {
    if (!actual.has(key)) problems.push("Thiếu · " + path);
    else if (actual.get(key) !== path)
      problems.push("Khác chữ hoa thường · " + path + " ↔ " + actual.get(key));
  }
  for (const [key, path] of actual)
    if (!expected.has(key)) problems.push("Ngoài bảng kê · " + path);
  for (const f of entries) if (!f.size) problems.push("Tệp rỗng · " + f.path);
  return { expected: expected.size, found: entries.length, problems };
}

export function ManifestCheck({ saved, save }: Props) {
  const [list, write] = useState("");
  const [entries, read] = useState<LocalEntry[]>();
  const [notice, say] = useState("");
  const check = entries && comparePaths(list, entries);
  const summary =
    check &&
    "Đối chiếu tên · dự kiến " +
      check.expected +
      " · đã chọn " +
      check.found +
      " · " +
      check.problems.length +
      " cảnh báo";
  return (
    <details className="manifest91">
      <summary>Đối chiếu thư mục với bảng kê · tùy chọn</summary>
      <p>
        Chỉ chọn thư mục bản sao dùng để giao. Trình duyệt đọc tên tương đối và
        kích thước tại máy. Không gửi tên hay tệp. Chỉ số lượng được ghi khi bạn
        chọn ghi kết quả.
      </p>
      <label>
        Đường dẫn dự kiến · mỗi dòng một tệp tính từ bên trong thư mục
        <textarea
          rows={4}
          value={list}
          onChange={(ev) => {
            write(ev.target.value);
            say("");
          }}
          placeholder="Mix/Bai01_v2.wav"
        />
      </label>
      <label className="wave-picker91">
        <span>Chọn thư mục bản sao</span>
        <input
          aria-label="Chọn thư mục bản sao"
          type="file"
          {...{ webkitdirectory: "" }}
          multiple
          onChange={(ev) => {
            const files = Array.from(ev.currentTarget.files ?? []);
            read(
              files.map((f) => ({
                path: f.webkitRelativePath.split("/").slice(1).join("/"),
                size: f.size,
              })),
            );
            ev.currentTarget.value = "";
            say("");
          }}
        />
        <small>
          {entries
            ? "Đã chọn " + entries.length + " tệp ở lần này"
            : "Chưa chọn thư mục"}
        </small>
      </label>
      <p>
        Chọn lại sau mỗi lần đổi tệp hoặc vị trí. Bảng này chỉ kiểm danh sách
        lúc chọn, chưa kiểm âm thanh, định dạng thật, quyền hay phụ thuộc FL
        Studio.
      </p>
      {check && summary && (
        <>
          <p aria-live="polite">
            <strong>{summary}</strong>
          </p>
          {check.problems.length > 0 ? (
            <>
              <ul>
                {check.problems.slice(0, 30).map((item, i) => (
                  <li key={i}>{item}</li>
                ))}
              </ul>
              {check.problems.length > 30 && <p>Đang hiện 30 cảnh báo đầu.</p>}
            </>
          ) : (
            <p>Tên khớp. Tiếp tục mở từng bản để kiểm nội dung.</p>
          )}
          <button
            disabled={
              !check.expected ||
              !check.found ||
              [saved, summary].join("\n").length > 6000
            }
            onClick={() => {
              save([saved, summary].filter(Boolean).join("\n"));
              say("Đã thêm số lượng vào nháp.");
            }}
          >
            Ghi kết quả đối chiếu
          </button>
          <button
            onClick={() => {
              read(undefined);
              say("");
            }}
          >
            Bỏ danh sách đã chọn
          </button>
        </>
      )}
      <small aria-live="polite">{notice}</small>
      {saved && (
        <>
          <h3>Các lượt đã ghi · chọn lại thư mục để kiểm mới</h3>
          {saved.split("\n").map((s, i, all) => (
            <p key={i}>
              {s}{" "}
              <button
                onClick={() => {
                  save(all.filter((_, j) => j !== i).join("\n"));
                  say("");
                }}
              >
                Bỏ kết quả {i + 1}
              </button>
            </p>
          ))}
        </>
      )}
    </details>
  );
}
