import { CoachSettings } from "./CloudCoach";
import { useState } from "react";
import { Link } from "react-router-dom";
import type { Snapshot } from "./models";
import { saveBlob } from "./song";

export function Profile() {
  const [snapshot, set] = useState<Snapshot>(),
    [file, choose] = useState<File>(),
    [busy, wait] = useState(false),
    [status, say] = useState("");
  async function action(task: "backup" | "check" | "recover", source?: File) {
    wait(true);
    say("");
    try {
      if (source && source.size > 128 * 1024 * 1024) throw Error();
      const url =
        task === "backup"
          ? "backup"
          : task === "check"
            ? "recover"
            : "recover?confirm=" + snapshot?.digest;
      const r = await fetch("/api/v1/" + url, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: source || "{}",
      });
      if (!r.ok) throw Error();
      if (task === "backup") {
        saveBlob(await r.blob(), "daw-learning-10.zip");
        say("Đã kiểm tra bản sao và gửi tới trình duyệt.");
      } else {
        set(await r.json());
        say(
          task === "recover"
            ? "Đã tạo thư viện riêng."
            : "Đã kiểm tra tệp. Chưa phục hồi.",
        );
      }
    } catch {
      say(
        "Không thể xử lý bản sao. Kiểm tra tệp và quyền ghi. Thư viện hiện tại được giữ nguyên.",
      );
      set(undefined);
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <Link to="/today">← Hôm nay</Link>
      <h1>Hồ sơ cục bộ</h1>
      <CoachSettings />
      <p>
        Thư viện được lưu trên máy. Bản sao chứa ghi chú, lịch sử, số đo và bản
        nháp. Gói ZIP gồm thư viện và sổ tự học, sáng tác, clap, các phiên bản dự án nếu đã tạo. Lưu
        riêng lịch ôn trong trình duyệt và tệp WAV, MIDI, FLP. Gói không mã hóa,
        hãy giữ ở nơi riêng tư.
      </p>
      <section>
        <h3>Sao lưu thư viện và sổ học</h3>
        <button
          className="cta"
          disabled={busy}
          onClick={() => action("backup")}
        >
          Tải bản sao
        </button>
      </section>
      <section>
        <h3>Khôi phục sang thư viện mới</h3>
        <p>
          Chọn bản sao tin cậy của bạn, tối đa 128 MiB. Việc phục hồi giữ nguyên
          thư viện đang mở.
        </p>
        <label>
          Kiểm tra bản sao
          <input
            type="file"
            accept=".zip,.sqlite3,.sqlite,.db"
            disabled={busy}
            onChange={(e) => {
              const f = e.target.files?.[0];
              choose(f);
              set(undefined);
              if (f) void action("check", f);
            }}
          />
        </label>
        <p role="status">{busy ? "Đang kiểm tra…" : status}</p>
        {snapshot && (
          <>
            {snapshot.legacy ? (
              <p role="alert">
                Bản SQLite cũ chỉ chứa thư viện chính. Không có sổ tự học, lịch
                sử sáng tác và bài clap. Giữ tệp .songs.sqlite3 gốc và tạo gói
                ZIP mới nếu còn máy cũ.
              </p>
            ) : (
              <p>
                {snapshot.notebook
                  ? "Gói 1 · Có sổ học kèm theo"
                  : "Gói 1 · Chưa có sổ riêng tại thời điểm sao lưu"}
              </p>
            )}
            <dl className="metrics">
              {snapshot.counts.map((c) => (
                <div key={c.title}>
                  <dt>{c.title}</dt>
                  <dd>{c.count}</dd>
                </div>
              ))}
            </dl>
            {snapshot.identifier ? (
              <>
                <p>
                  Dừng máy chủ bằng Ctrl+C rồi mở bản phục hồi từ thư mục dự án.
                  Chạy start-v2.cmd không tham số để trở về thư viện cũ.
                </p>
                <code>.\\start-v2.cmd --copy {snapshot.identifier}</code>
              </>
            ) : (
              <button disabled={busy} onClick={() => action("recover", file)}>
                Xác nhận tạo bản phục hồi riêng
              </button>
            )}
          </>
        )}
      </section>
    </>
  );
}
