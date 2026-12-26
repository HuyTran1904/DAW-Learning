import type { Composition } from "./models";
import { useEffect, useRef, useState } from "react";
import { readEntries, nextPractice, dayOf, type Entry } from "./submissionMetrics";
import { examplePrompt } from "./reviewExample";
export type Attempt = {
  example?: string;
  skill: string;
  title?: string;
  date: number;
  repeat: boolean;
};
function readLoop(raw: unknown): Composition | undefined {
  if (!raw || typeof raw !== "object") return;
  const {key,style,bars,easy,tempo,mode="minor"} = raw as Composition;
  if (typeof key !== "string" || !/^[A-G][#b]?$/.test(key) ||
      !["minor","major"].includes(mode) || !["", "Neo-Soul","R&B","Pop R&B","Trap","Modern Pop","Pop Ballad"].includes(style) ||
      !Number.isInteger(bars) || bars < 1 || bars > 128 || typeof easy !== "boolean" ||
      typeof tempo !== "number" || !Number.isInteger(tempo) || tempo < 40 || tempo > 220) return;
  return {key,style,bars,easy,tempo,mode};
}

export type Prefs = {
  loop?: Composition;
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
  daw: "FL Studio",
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
    const example = examplePrompt(a.skill, a.example) ? a.example : undefined;
    return { skill: a.skill, title: a.title, date: a.date, repeat: a.repeat, example };
  });
  return {
    ...base,
    attempts,
    submissions: item.version === 3 ? readEntries(item.submissions) : [],
    daw: item.daw,
    genre: item.genre,
    longTerm: item.longTerm,
    loop: item.version===3 ? readLoop(item.loop) : undefined,
  };
}
export function CoachMemory({
  prefs,
  resumeLoop,
  change,
  openHistory = false,
  forget,
}: {
  prefs: Prefs;
  resumeLoop?: (loop: Composition) => void;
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
  const exercise=nextPractice(prefs.submissions);
  const snapshot=useRef<string|null|undefined>(undefined);
  const [stale,markStale]=useState(false);
  useEffect(()=>{
    if(!ready)return;
    function invalidate(event:StorageEvent){
      if(event.storageArea!==localStorage || (event.key!==null && event.key!==key))return;
      markStale(true);
      if(event.newValue===null){
        forget();
        say("Tab khác đã xóa hồ sơ. Mở lại trước khi lưu.");
      }else say("Tab khác đã cập nhật. Mở lại hồ sơ trước khi lưu.");
    }
    window.addEventListener("storage",invalidate);
    return ()=>window.removeEventListener("storage",invalidate);
  },[key,ready,forget]);
  function switchScope() {
    snapshot.current=undefined;
    markStale(false);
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
            thanh, MIDI, tên tệp hay hội thoại. Bấm Lưu để giữ DAW chính, mục tiêu, lịch
            ôn, tự đánh giá, vòng hợp âm đã chọn, ký hiệu nốt hoặc tần số của ví dụ vừa luyện và các lần đo đã chọn kèm ghi chú.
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
                  snapshot.current=raw;
                  markStale(false);
                  say(raw ? "Đã mở" : "Chưa có dữ liệu");
                })
              }
            >
              Mở hồ sơ
            </button>
          </div>
          {prefs.loop && (
            <div className="tools">
              <strong>{prefs.loop.style} · {prefs.loop.key}{prefs.loop.mode==="major"?" trưởng":"m"} · {prefs.loop.bars} ô · {prefs.loop.tempo} BPM</strong>
              <button type="button" onClick={() => prefs.loop && resumeLoop?.(prefs.loop)}>Tập tiếp vòng hợp âm</button>
              <button type="button" onClick={() => change({...prefs,loop:undefined})}>Gỡ vòng khỏi bản nháp</button>
            </div>
          )}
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
              Phong cách yêu thích
              <input
                maxLength={60}
                value={prefs.genre}
                onChange={(e) => change({ ...prefs, genre: e.target.value })}
              />
            </label>
          </div>
          {exercise&&<section className="labTry">
            <strong>Ôn tiếp · {exercise.title}</strong>
            <p>{exercise.why} {exercise.task}</p>
            <small>{exercise.check} Số đo chưa chứng minh thành thạo.</small>
            <div className="tools">
              <button type="button" onClick={()=>change({...prefs,review:"Tập một ô chậm hơn · "+exercise.title})}>Bài dễ hơn</button>
              <button type="button" onClick={()=>change({...prefs,review:exercise.check.slice(0,220)})}>Nghe lại</button>
              <button type="button" onClick={()=>change({...prefs,review:"So hai cách xử lý trên bản sao · "+exercise.title})}>Học sâu</button>
              <button type="button" onClick={()=>change({...prefs,review:(dayOf(Date.now()+86400000)+" · "+exercise.task).slice(0,220)})}>Ôn ngày mai</button>
            </div>
          </section>}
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
                  if(stale || localStorage.getItem(key)!==(snapshot.current??null)){
                    markStale(true);
                    say("Hồ sơ đã có bản lưu khác. Mở lại trước khi ghi.");
                    return;
                  }
                  const data=serialize();
                  localStorage.setItem(key,data);
                  snapshot.current=data;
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
                  if(stale || localStorage.getItem(key)!==(snapshot.current??null)){
                    say("Mở lại hồ sơ để kiểm tra bản mới nhất trước khi xóa.");
                    return;
                  }
                  localStorage.removeItem(key);
                  snapshot.current=null;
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
                    snapshot.current=localStorage.getItem(key);
                    markStale(false);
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
