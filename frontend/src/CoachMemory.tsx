import { useState } from "react";
import { readEntries, type Entry } from "./submissionMetrics";
export type Attempt = {
  skill: string;
  title?: string;
  date: number;
  repeat: boolean;
};
export type Prefs = {
  attempts: Attempt[];
  submissions: Entry[];
  longTerm: string;
  daw: string;
  genre: string;
  goal: string;
  level: "new" | "basic" | "deep";
  review: string;
};
export const blank: Prefs = {
  goal: "",
  level: "new",
  review: "",
  attempts: [],
  submissions: [],
  daw: "",
  genre: "",
  longTerm: "",
};
export function read(raw: string, key: string): Prefs {
  const item = JSON.parse(raw);
  if (
    ![1, 2, 3].includes(item?.version) ||
    item.key !== key ||
    typeof item.goal !== "string" ||
    item.goal.length > 120 ||
    !["new", "basic", "deep"].includes(item.level) ||
    typeof item.review !== "string" ||
    item.review.length > 220
  )
    throw Error();
  const base = {
    ...blank,
    goal: item.goal,
    level: item.level,
    review: item.review,
  };
  if (item.version === 1) return base;
  if (
    ![item.daw, item.genre, item.longTerm].every(
      (v) => typeof v === "string" && v.length <= 120,
    ) ||
    item.genre.length > 60 ||
    !Array.isArray(item.attempts) ||
    item.attempts.length > 32
  )
    throw Error();
  const attempts = item.attempts.map((a: Attempt) => {
    if (
      !a ||
      typeof a.skill !== "string" ||
      !/^[a-z0-9-]{1,48}$/.test(a.skill) ||
      (a.title !== undefined &&
        (typeof a.title !== "string" || a.title.length > 64)) ||
      typeof a.repeat !== "boolean" ||
      !Number.isSafeInteger(a.date) ||
      a.date < 0 ||
      a.date > 8640000000000000 - 604800000
    )
      throw Error();
    return { skill: a.skill, title: a.title, date: a.date, repeat: a.repeat };
  });
  return {
    ...base,
    attempts,
    submissions: item.version === 3 ? readEntries(item.submissions) : [],
    daw: item.daw,
    genre: item.genre,
    longTerm: item.longTerm,
  };
}
export function CoachMemory({
  prefs,
  change,
  openHistory = false,
  forget,
}: {
  prefs: Prefs;
  change: (p: Prefs) => void;
  openHistory?: boolean;
  forget: () => void;
}) {
  const [open, toggle] = useState(openHistory);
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
    const text = JSON.stringify({ ...prefs, key, version: 3 });
    if (new Blob([text]).size > 65536) throw Error();
    return text;
  }
  return (
    <details open={open} onToggle={(e) => toggle(e.currentTarget.open)}>
      <summary>Ghi nhớ trên máy · chỉ lưu khi bấm Lưu</summary>
      {open && (
        <>
          <p>
            Đặt tên hồ sơ và dự án trước khi chọn mục tiêu. Dữ liệu trong trình
            duyệt này có thể được đọc bởi người dùng chung máy. Không lưu âm
            thanh, MIDI, tên tệp hay hội thoại. Bấm Lưu để giữ mục tiêu, lịch
            ôn, tự đánh giá và các lần đo đã chọn kèm ghi chú.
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
            Mục tiêu dài hạn
            <input
              maxLength={120}
              value={prefs.longTerm}
              onChange={(e) => change({ ...prefs, longTerm: e.target.value })}
            />
          </label>
          <div className="tools">
            <label>
              DAW đang học
              <input
                maxLength={120}
                value={prefs.daw}
                onChange={(e) => change({ ...prefs, daw: e.target.value })}
              />
            </label>
            <label>
              Phong cách yêu thích
              <input
                maxLength={60}
                value={prefs.genre}
                onChange={(e) => change({ ...prefs, genre: e.target.value })}
              />
            </label>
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
                  if (!f || f.size > 65536) {
                    say("Chọn bản sao không quá 64 KiB");
                    return;
                  }
                  const input = e.target;
                  let text: string;
                  try {
                    text = await f.text();
                  } catch {
                    if (input.dataset.scope === key && input.isConnected)
                      say("Không đọc được bản sao.");
                    return;
                  }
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
