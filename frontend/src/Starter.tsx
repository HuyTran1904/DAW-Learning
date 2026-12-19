import { useEffect, useState, useRef } from "react";
import { Link } from "react-router-dom";
import { request } from "./http";
import type { Lesson, Starter, StarterProfile } from "./models";
import "./starter.css";

export function FirstSession({
  lessons,
  refresh,
}: {
  lessons: Lesson[];
  refresh: () => void;
}) {
  const [data, set] = useState<Starter>(),
    [status, say] = useState("Đang mở buổi học…"),
    [busy, wait] = useState(false);
  const player = useRef<HTMLAudioElement | null>(null);
  function load() {
    request<Starter>("starter")
      .then((x) => {
        set(x);
        say("");
      })
      .catch(() => say("Không mở được buổi học."));
  }
  useEffect(load, []);
  if (!data)
    return (
      <section>
        <p role="status">{status}</p>
        <button onClick={load}>Thử lại</button>
      </section>
    );
  const p = data.profile;
  function change(values: Partial<StarterProfile>) {
    if (data) set({ ...data, profile: { ...data.profile, ...values } });
    say("Có thay đổi chưa lưu");
  }
  async function save() {
    if (!data || busy) return;
    wait(true);
    try {
      set(
        await request<Starter>("starter", "PUT", {
          profile: p,
          version: data.version,
        }),
      );
      say("Đã lưu buổi học trên máy");
      refresh();
    } catch (e) {
      say(
        e instanceof Error && e.message === "conflict"
          ? "Hồ sơ đã đổi ở tab khác. Sao chép ghi chú rồi tải lại trang."
          : "Chưa lưu được. Kiểm tra kết nối rồi thử lại.",
      );
    } finally {
      wait(false);
    }
  }
  const next = data.steps.findIndex((s) => !p.checked.includes(s.key));
  return (
    <div className="starter">
      <Link to="/learn">← Học tập</Link>
      <h1>Buổi học đầu tiên</h1>
      <section>
        <small>120 BPM · 2 ô nhịp · khoảng 20 phút</small>
        <h2>Nghe xem tiếng kick thay đổi thế nào</h2>
        <p>
          Bản B giảm âm lượng kick. Phát từng bản với cùng mức loa và tập trung
          vào phách đầu. Mẫu này chỉ minh họa một cách phối.
        </p>
        <div className="firstGrid">
          {["A", "B"].map((v) => (
            <div key={v}>
              <audio
                controls
                preload="metadata"
                aria-label={"Nghe bản " + v}
                src={"/api/v1/starter/" + v + ".wav"}
                onPlay={(e) => {
                  if (player.current !== e.currentTarget)
                    player.current?.pause();
                  player.current = e.currentTarget;
                }}
              />
              <a
                href={"/api/v1/starter/" + v + ".wav"}
                download={"Buoi-01-" + v + ".wav"}
              >
                Tải WAV {v}
              </a>
            </div>
          ))}
        </div>
        <details>
          <summary>Dựng lại trong FL Studio</summary>
          <p>
            Giải nén rồi kéo ba WAV trong Tracks vào Playlist từ đầu ô 1. Mở
            Huong-dan.txt để lưu FLP. Dùng MIDI để sửa nốt.
          </p>
          <a download="Buoi-01.zip" href="/api/v1/starter/project.zip">
            Tải dự án mẫu ZIP
          </a>
          <p>
            Mất tiếng? Thử WAV A rồi kiểm tra Audio settings và meter Master.
            Kiểm tra Input trong MIDI settings hoặc vẽ nốt bằng chuột.
          </p>
        </details>
      </section>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void save();
        }}
      >
        <fieldset disabled={busy}>
          <details>
            <summary>Hồ sơ và mục tiêu</summary>
            <div className="firstGrid">
              {["Nhạc lý", "Piano / keyboard", "Sử dụng DAW", "Thanh nhạc"].map(
                (label, i) => (
                  <label key={label}>
                    {label}
                    <select
                      value={p.levels[i]}
                      onChange={(e) =>
                        change({
                          levels: p.levels.map((x, j) =>
                            i === j ? e.target.value : x,
                          ),
                        })
                      }
                    >
                      {data.choices.map((x) => (
                        <option key={x}>{x}</option>
                      ))}
                    </select>
                  </label>
                ),
              )}
              {(["genre", "gear", "short", "long"] as const).map((key, i) => (
                <label key={key}>
                  {
                    [
                      "Thể loại yêu thích",
                      "Thiết bị hiện có",
                      "Mục tiêu tuần này",
                      "Mục tiêu dài hạn",
                    ][i]
                  }
                  <input
                    maxLength={300}
                    value={p[key]}
                    onChange={(e) => change({ [key]: e.target.value })}
                  />
                </label>
              ))}
              <label>
                Phút học mỗi ngày
                <input
                  type="number"
                  required
                  min={1}
                  max={240}
                  value={p.minutes || ""}
                  onInvalid={(e) => {
                    const panel = e.currentTarget.closest("details");
                    if (panel) panel.open = true;
                  }}
                  onChange={(e) => change({ minutes: Number(e.target.value) })}
                />
              </label>
              <label>
                Kỹ năng đích
                <select
                  value={p.target}
                  onChange={(e) => change({ target: e.target.value })}
                >
                  <option value="">Chưa chọn</option>
                  {lessons.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.title}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            {!p.target && (
              <>
                <p>
                  Gợi ý từ hồ sơ đã lưu · {data.reason} Hãy thử trên dự án mới
                  trước khi chọn.
                </p>
                <button
                  type="button"
                  onClick={() => change({ target: data.suggested })}
                >
                  Chọn {lessons.find((l) => l.id === data.suggested)?.title}
                </button>
              </>
            )}
          </details>
          <h2>
            Thực hành · {p.checked.length}/{data.steps.length}
          </h2>
          <progress
            max={data.steps.length}
            value={p.checked.length}
            aria-label="Số bước tự đánh dấu"
          />
          <p>
            {next < 0
              ? "Đã tự đánh dấu đủ các bước. Hãy nghe lại để kiểm tra."
              : "Tiếp theo · " + data.steps[next].title}
          </p>
          {data.steps.map((s, i) => (
            <section key={s.key}>
              <label className="checkStep">
                <input
                  type="checkbox"
                  checked={p.checked.includes(s.key)}
                  onChange={(e) =>
                    change({
                      checked: e.target.checked
                        ? [...p.checked, s.key]
                        : p.checked.filter((x) => x !== s.key),
                    })
                  }
                />
                {i + 1}. {s.title}
              </label>
              <p>{s.instruction}</p>
            </section>
          ))}
          <label>
            Mốc nghe, bản đã chọn và lý do
            <textarea
              maxLength={2000}
              rows={4}
              value={p.reflection}
              onChange={(e) => change({ reflection: e.target.value })}
            />
          </label>
        </fieldset>
        <div className="firstSave">
          <button className="cta" disabled={busy}>
            Lưu buổi học
          </button>
          <small role="status">{status}</small>
        </div>
      </form>
      <Link className="row" to="/studio/analyze">
        Đo bản xuất →
      </Link>
      <Link className="row" to="/studio/compare">
        So sánh A/B →
      </Link>
    </div>
  );
}
