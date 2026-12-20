import { useState } from "react";
export type Prefs = {
  goal: string;
  level: "new" | "basic" | "deep";
  review: string;
};
export const blank: Prefs = { goal: "", level: "new", review: "" };
function read(raw: string, key: string): Prefs {
  const item = JSON.parse(raw);
  if (
    item?.version !== 1 ||
    item.key !== key ||
    typeof item.goal !== "string" ||
    item.goal.length > 120 ||
    !["new", "basic", "deep"].includes(item.level) ||
    typeof item.review !== "string" ||
    item.review.length > 220
  )
    throw Error();
  return { goal: item.goal, level: item.level, review: item.review };
}
export function CoachMemory({
  prefs,
  change,
  forget,
}: {
  prefs: Prefs;
  change: (p: Prefs) => void;
  forget: () => void;
}) {
  const [open, toggle] = useState(false);
  const [profile, setProfile] = useState("");
  const [project, setProject] = useState("");
  const [message, say] = useState("");
  const key =
    "daw-coach-v1/" + JSON.stringify([profile.trim(), project.trim()]);
  const ready = !!profile.trim() && !!project.trim();
  function switchScope() {
    forget();
    say("");
  }
  function run(action: () => void) {
    try {
      action();
    } catch {
      say("Không đọc được dữ liệu hoặc sai hồ sơ, dự án.");
    }
  }
  function serialize() {
    return JSON.stringify({ ...prefs, key, version: 1 });
  }
  return (
    <details onToggle={(e) => toggle(e.currentTarget.open)}>
      <summary>Ghi nhớ trên máy · chỉ lưu khi bấm Lưu</summary>
      {open && (
        <>
          <p>
            Đặt tên hồ sơ và dự án trước khi chọn mục tiêu. Dữ liệu trong trình
            duyệt này có thể được đọc bởi người dùng chung máy. Không lưu âm
            thanh hay hội thoại.
          </p>
          <div className="tools">
            <label>
              Hồ sơ Coach
              <input
                maxLength={40}
                value={profile}
                onChange={(e) => {
                  setProfile(e.target.value);
                  switchScope();
                }}
              />
            </label>
            <label>
              Dự án học
              <input
                maxLength={40}
                value={project}
                onChange={(e) => {
                  setProject(e.target.value);
                  switchScope();
                }}
              />
            </label>
            <button
              type="button"
              disabled={!ready}
              onClick={() =>
                run(() => {
                  const raw = localStorage.getItem(key);
                  forget();
                  if (raw) change(read(raw, key));
                  say(raw ? "Đã mở" : "Chưa có dữ liệu");
                })
              }
            >
              Mở hồ sơ
            </button>
          </div>
          <label>
            Bài ôn và ngày hẹn
            <input
              maxLength={220}
              value={prefs.review}
              onChange={(e) => change({ ...prefs, review: e.target.value })}
            />
          </label>
          <div className="tools">
            <button
              type="button"
              disabled={!ready}
              onClick={() =>
                run(() => {
                  localStorage.setItem(key, serialize());
                  say("Đã lưu trên máy");
                })
              }
            >
              Lưu mục tiêu và bài ôn
            </button>
            <button
              type="button"
              onClick={() => {
                switchScope();
                setProject("");
                setProfile("");
              }}
            >
              Quên phiên này
            </button>
            <button
              type="button"
              disabled={!ready}
              onClick={() =>
                run(() => {
                  localStorage.removeItem(key);
                  forget();
                  say("Đã xóa dự án học");
                })
              }
            >
              Xóa dữ liệu dự án
            </button>
            <button
              type="button"
              disabled={!ready}
              onClick={() =>
                run(() => {
                  const a = document.createElement("a");
                  a.download = "coach.json";
                  a.href =
                    "data:application/json;charset=utf-8," +
                    encodeURIComponent(serialize());
                  a.click();
                })
              }
            >
              Sao lưu
            </button>
            <label>
              Khôi phục
              <input
                type="file"
                accept=".json"
                disabled={!ready}
                onChange={async (e) => {
                  const f = e.target.files?.[0];
                  e.target.value = "";
                  if (!f || f.size > 4096) {
                    say("Chọn bản sao nhỏ hơn 4 KB");
                    return;
                  }
                  const input = e.target;
                  const text = await f.text();
                  if (input.dataset.scope !== key || !input.isConnected) return;
                  run(() => {
                    const value = read(text, key);
                    forget();
                    change(value);
                    say("Đã đọc bản sao. Kiểm tra rồi bấm Lưu.");
                  });
                }}
                data-scope={key}
              />
            </label>
          </div>
          <span aria-live="polite">{message}</span>
        </>
      )}
    </details>
  );
}
