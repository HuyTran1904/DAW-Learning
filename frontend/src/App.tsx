import { useEffect, useState, useRef } from "react";
import { Journey, Journal, Preview } from "./Journey";
import { Daily } from "./Daily";
import { request } from "./http";
import type { Calendar as CalendarData } from "./models";
import { Calendar } from "./Calendar";
import { FirstSession } from "./Starter";
import { Course, Portfolio } from "./Projects";
import { Analyzer, History } from "./Analyzer";
import { Compare } from "./Compare";
import { Profile } from "./Profile";
import { Diagnostic, Ear, Stems } from "./Practice";
import { Roll } from "./Roll";
import { Studio } from "./Studio";
import { NavLink, Link, Navigate, Route, Routes } from "react-router-dom";
import {
  AudioLines,
  Box,
  Flame,
  Zap,
  CircleUserRound,
  Headphones,
  Drum,
  LibraryBig,
  House,
  Map,
  ChartNoAxesColumn,
  SlidersHorizontal,
  Piano,
  ArrowRight,
  ArrowLeft,
  Play,
  Square,
  ChevronLeft,
  ChevronRight,
  CheckCircle2,
} from "lucide-react";
import { move, type Library, type Store, type Score } from "./score";
import { usePlayer } from "./audio";

const tabs = [
  ["today", "Hôm nay", House],
  ["learn", "Học tập", Map],
  ["practice", "Luyện tập", Piano],
  ["studio", "Studio", SlidersHorizontal],
  ["progress", "Tiến độ", ChartNoAxesColumn],
] as const;
const title = "Sửa tiếng clap vào trễ";
function HomeListen({ score }: { score: Score }) {
  const { play, playing } = usePlayer();
  return (
    <button aria-pressed={!!playing} onClick={() => play(score, "Mẫu", false)}>
      {playing ? "Dừng mẫu" : "Nghe mẫu"}
    </button>
  );
}
function Cover() {
  return (
    <svg viewBox="0 0 360 260" aria-hidden="true" className="cover">
      <circle cx="180" cy="130" r="119" fill="#514478" />
      <g transform="translate(52 54) rotate(-12 120 80)">
        <rect width="250" height="174" y="9" rx="18" fill="#181521" />
        <rect width="250" height="174" rx="18" fill="#bca8ff" />
        <rect x="14" y="14" width="222" height="42" rx="9" fill="#2a233b" />
        {[0, 1, 2, 3].map((i) => (
          <g key={i}>
            <circle cx={37 + i * 35} cy="35" r="12" fill="#81749f" />
            <path
              d={"M" + (37 + i * 35) + " 35 l5 -9"}
              stroke="white"
              strokeWidth="3"
            />
          </g>
        ))}
        <path
          d="M170 35h9l5 -9 6 18 7 -23 7 19 5 -5h13"
          stroke="#8eead0"
          strokeWidth="3"
          fill="none"
        />
        {Array.from({ length: 16 }, (_, i) => (
          <rect
            key={i}
            x={15 + (i % 8) * 28}
            y={70 + Math.floor(i / 8) * 46}
            width="24"
            height="40"
            rx="5"
            fill={
              i === 4 || i === 12 ? "#ffac87" : i % 3 ? "#493b69" : "#766297"
            }
          />
        ))}
      </g>
    </svg>
  );
}
function DailyTime() {
  const [day, set] = useState<CalendarData>();
  useEffect(() => {
    let live = true;
    request<CalendarData>("calendar?day=")
      .then((d) => {
        if (live) set(d);
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, []);
  const today = day?.week.find((d) => d.date === day.today);
  const minutes = today?.actual ?? 0,
    goal = today?.budget;
  return (
    <Link className="timeToday" to="/progress/calendar">
      <svg viewBox="0 0 48 48" aria-hidden="true">
        <circle
          cx="24"
          cy="24"
          r="20"
          fill="none"
          stroke="#464d68"
          strokeWidth="5"
        />
        {goal && goal > 0 ? (
          <circle
            cx="24"
            cy="24"
            r="20"
            fill="none"
            stroke="var(--lav)"
            strokeLinecap="round"
            strokeWidth="5"
            pathLength="100"
            strokeDasharray={Math.min(100, (minutes / goal) * 100) + " 100"}
            transform="rotate(-90 24 24)"
          />
        ) : (
          <path
            d="M24 11v13l9 5"
            fill="none"
            stroke="var(--a)"
            strokeWidth="3"
          />
        )}
      </svg>
      <span>
        Hôm nay
        <br />
        {today && (
          <>
            <b>
              {minutes}
              {goal ? " / " + goal : ""} phút
            </b>
            <br />
          </>
        )}
        Mở lịch học
      </span>
    </Link>
  );
}
export function App({ store, label }: { store: Store; label: string }) {
  const [data, set] = useState<Library>(),
    [error, fail] = useState(false);
  const sequence = useRef(0);
  function reload() {
    const token = ++sequence.current;
    fail(false);
    store
      .load()
      .then((value) => {
        if (sequence.current === token) set(value);
      })
      .catch(() => {
        if (sequence.current === token) fail(true);
      });
  }
  useEffect(reload, [store]);
  if (!data)
    return (
      <main>
        {error ? (
          <button onClick={reload}>Không mở được thư viện · Thử lại</button>
        ) : (
          "Đang mở phòng học…"
        )}
      </main>
    );
  const active = data.draft.revision > 0;
  const passed = data.results[0]?.passed && data.draft.step === 4;
  const unfinished = data.lessons.find(
    (l) => l.id === data.resume && l.steps < 3,
  );
  const due = data.lessons.find((l) => l.due);
  const suggestion = [
    ...data.suggested,
    "groove",
    ...data.path,
    ...data.lessons.map((l) => l.id),
  ]
    .map((id) =>
      data.lessons.find(
        (l) => l.id === id && l.steps < 3 && l.id !== "midi_edit",
      ),
    )
    .find(Boolean);
  const nextLesson =
    active && !passed
      ? undefined
      : unfinished || due || (passed ? suggestion : undefined);
  const free = passed && !nextLesson;
  const destination = nextLesson
    ? "/learn/" + nextLesson.id
    : free
      ? "/practice"
      : "/practice/clap";

  const launch = (
    <Link className="cta" to={destination}>
      {free
        ? "Chọn bài tự luyện"
        : nextLesson?.due
          ? "Ôn lại"
          : active || nextLesson
            ? "Học tiếp"
            : "Bắt đầu học"}{" "}
      <ArrowRight />
    </Link>
  );
  const listen = (
    <Link to="/practice/clap" className="row">
      <Piano />
      {title}
      <ChevronRight />
    </Link>
  );
  return (
    <>
      <aside>
        <strong>
          <svg viewBox="0 0 40 40" aria-hidden="true">
            <defs>
              <linearGradient id="brandWave">
                <stop stopColor="#80c8dc" />
                <stop offset="1" stopColor="#c3a7ed" />
              </linearGradient>
            </defs>
            <path
              d="M1 20h5l4-8 5 17 5-25 5 31 5-21 4 6h5"
              fill="none"
              stroke="url(#brandWave)"
              strokeWidth="2.6"
              strokeLinejoin="round"
              strokeLinecap="round"
            />
          </svg>
          <span>
            DAW Learning<small>Studio · 2.1</small>
          </span>
        </strong>
        <nav>
          {tabs.map(([path, name, Icon]) => (
            <NavLink key={path} to={"/" + path}>
              <Icon />
              {name}
            </NavLink>
          ))}
        </nav>
        <Routes>
          <Route
            path="/practice"
            element={
              <div className="practiceExtras">
                <Link to="/practice/ear">
                  <Headphones />
                  Luyện tai
                </Link>
                <Link to="/practice/clap">
                  <Drum />
                  Nhịp và groove
                </Link>
                <Link to="/practice/triad">
                  <Piano />
                  Piano Roll
                </Link>
                <Link to="/studio/compare">
                  <AudioLines />
                  So sánh ABX
                </Link>
                <Link to="/studio/portfolio">
                  <LibraryBig />
                  Portfolio
                </Link>
                <DailyTime />
              </div>
            }
          />
        </Routes>
      </aside>
      <main>
        <header>
          <span className="chapter">
            <Routes>
              <Route
                path="/practice"
                element={
                  <span className="module">
                    <Box />
                    <span>
                      Luyện tập hằng ngày · Luyện tai
                      <small>
                        {data.lessons.filter((l) => l.steps === 3).length}/
                        {data.lessons.length} bài đủ bước{" "}
                        <progress
                          max={data.lessons.length}
                          value={
                            data.lessons.filter((l) => l.steps === 3).length
                          }
                        />
                      </small>
                    </span>
                  </span>
                }
              />
              <Route
                path="/practice/clap"
                element={<>Nhịp cơ bản · Bước {data.draft.step + 1}/5</>}
              />
              <Route path="/studio" element="Studio · Phòng thực hành" />
              <Route
                path="*"
                element={
                  <>
                    Phòng học ·{" "}
                    {data.lessons.find((l) => l.id === data.resume)?.title ||
                      "Nhạc nền tảng"}
                  </>
                }
              />
            </Routes>
          </span>
          <span className="scoreline">
            <span>
              <Flame />
              {data.rewards.streak} ngày
            </span>
            <span>
              <Zap />
              {data.rewards.total} XP
            </span>
          </span>
          <Link to="/profile">
            <CircleUserRound />
            <small title={label}>Hồ sơ</small>
          </Link>
        </header>
        <Routes>
          <Route
            path="/today"
            element={
              <>
                <h1>Hôm nay</h1>
                {data.rewards.review && (
                  <Link to="/practice/clap">
                    Lịch ôn clap · {data.rewards.review}
                  </Link>
                )}
                {nextLesson || free ? (
                  <section className="hero">
                    <div>
                      <b>
                        {nextLesson
                          ? nextLesson.minutes +
                            " phút · " +
                            nextLesson.steps +
                            "/3 bước"
                          : "Tự luyện"}
                      </b>
                      <h2>{nextLesson?.title || "Chọn thử thách tiếp theo"}</h2>
                      <p>
                        {nextLesson?.objective ||
                          "Thử phân biệt hai bản phối bằng tai."}
                      </p>
                      {launch}
                    </div>
                    <Cover />
                  </section>
                ) : (
                  <section className="hero">
                    <div>
                      <b>
                        {active
                          ? "TIẾP TỤC · BƯỚC " + (data.draft.step + 1)
                          : "BÀI ĐẦU TIÊN"}{" "}
                        / 100 BPM
                      </b>
                      <h2>{title}</h2>
                      <p>
                        {active
                          ? data.draft.step === 4
                            ? data.results[0]?.message
                            : "Bạn đang ở bước " +
                              steps[data.draft.step] +
                              ". Clap thứ hai ở ô " +
                              (1 + data.draft.score.notes[3].tick / 600) +
                              "."
                          : "Nghe nhịp trống, tìm tiếng vỗ tay lệch phách và kéo nó về đúng chỗ."}
                      </p>
                      <div className="tools">
                        {launch}
                        <HomeListen score={data.target} />
                      </div>
                    </div>
                    <Cover />
                  </section>
                )}
                <Link className="row" to="/practice">
                  <AudioLines />
                  Thử thách nghe · Nhận biết thay đổi EQ
                  <ChevronRight />
                </Link>
                {data.resume && !nextLesson && (
                  <Link className="row" to={"/learn/" + data.resume}>
                    Tiếp tục ·{" "}
                    {data.lessons.find((l) => l.id === data.resume)?.title}
                    <ChevronRight />
                  </Link>
                )}
                <Journal data={data} refresh={reload} />
                <h3>Góc tự luyện</h3>
                <Link to="/progress/calendar" className="row">
                  Lịch học ngày và tuần <ChevronRight />
                </Link>
                <History latest />
                <Link className="row" to="/learn">
                  <Map />
                  Hành trình của tôi
                  <ChevronRight />
                </Link>
                <Link className="row" to="/progress">
                  <ChartNoAxesColumn />
                  Nhật ký luyện tập
                  <ChevronRight />
                </Link>
              </>
            }
          />
          <Route
            path="/learn"
            element={<Journey data={data} refresh={reload} />}
          />
          <Route
            path="/learn/:id"
            element={<Preview data={data} refresh={reload} />}
          />
          <Route
            path="/practice"
            element={
              <>
                <h1 id="daily">Luyện tập hằng ngày</h1>
                <Daily data={data} />
                <h3>Bài tập khác</h3>
                <Link className="row" to="/practice/ear">
                  <AudioLines />
                  Luyện tai
                </Link>
                <Link className="row" to="/studio">
                  <SlidersHorizontal />
                  Thực hành DAW
                </Link>
                {listen}
                <Link className="row" to="/practice/triad">
                  <Piano />
                  Dựng hợp âm Đô trưởng
                </Link>
                <Link className="row" to="/practice/bass">
                  <Piano />
                  Rút ngắn nốt bass
                </Link>
              </>
            }
          />
          <Route path="/studio" element={<Studio refresh={reload} />} />
          <Route path="/studio/analyze" element={<Analyzer />} />
          <Route path="/studio/history" element={<History />} />
          <Route path="/studio/compare" element={<Compare />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/practice/ear" element={<Ear />} />
          <Route path="/studio/stems" element={<Stems />} />
          <Route
            path="/learn/check"
            element={<Diagnostic refresh={reload} />}
          />
          <Route
            path="/progress"
            element={
              <>
                <h1>Tiến độ</h1>
                <section>
                  <b>Hành trình kỹ năng</b>
                  <p>
                    {data.lessons.filter((l) => l.steps === 3).length}/
                    {data.lessons.length} bài đủ bước ·{" "}
                    {data.lessons.filter((l) => l.confirmed).length} kỹ năng có
                    minh chứng
                  </p>
                  <progress
                    aria-label="Bài đủ bước"
                    max={data.lessons.length}
                    value={data.lessons.filter((l) => l.steps === 3).length}
                  />
                  {due && (
                    <Link to={"/learn/" + due.id}>
                      Đến hạn ôn · {due.title}
                    </Link>
                  )}
                  {data.results[0] && <p>{data.results[0].message}</p>}
                </section>
                <Link to="/progress/calendar" className="row">
                  Lịch học và tổng kết tháng <ChevronRight />
                </Link>
                <Journal data={data} refresh={reload} />
                <section>
                  <b>THỰC HÀNH CÓ KIỂM TRA</b>
                  <h3>
                    {data.rewards.total} XP · Chuỗi {data.rewards.streak} ngày
                  </h3>
                  <p>
                    {data.rewards.days} ngày thực hành · Kỷ lục{" "}
                    {data.rewards.best} ngày
                  </p>
                  <p>
                    Chỉnh nốt rồi nộp để tính ngày theo giờ Việt Nam. Ghi phút
                    riêng không cộng XP. XP không xác nhận thành thạo.
                  </p>
                  <p>
                    +5 XP mỗi mốc: lần đầu thực hành, lần đầu đạt mục tiêu và
                    mỗi kỳ ôn đến hạn làm đúng.
                  </p>
                  {data.rewards.review && (
                    <Link to="/practice/clap">
                      Ôn clap · {data.rewards.review} <ChevronRight />
                    </Link>
                  )}
                  {data.rewards.awards.map((a, i) => (
                    <p key={i}>
                      {a.day} · {a.reason} · +{a.xp} XP
                    </p>
                  ))}
                  <h3>Thành tích</h3>
                  {[
                    "Thực hành lần đầu",
                    "Ba ngày liên tiếp",
                    "Sửa đúng clap",
                    "Trở lại đúng hẹn",
                  ].map((name) => (
                    <div key={name}>
                      {data.rewards.achievements.includes(name)
                        ? "✓ Đã đạt"
                        : "Chưa đạt"}{" "}
                      · {name}
                    </div>
                  ))}
                </section>
                <h3>Lịch sử bài clap</h3>
                {!data.results.length && (
                  <p>Chưa có lần nộp. Hãy thử chỉnh một nốt đầu tiên.</p>
                )}
                {data.results.map((r) => (
                  <details key={r.attempt_id}>
                    <summary>
                      {new Date(r.saved).toLocaleString("vi-VN", {
                        timeZone: "Asia/Ho_Chi_Minh",
                      })}{" "}
                      · {r.passed ? "Đạt mục tiêu" : "Cần thử lại"} ·{" "}
                      {r.xp || 0} XP
                    </summary>
                    <p>{r.message}</p>
                    <p>
                      Giới hạn ±10 ms trên nhịp thẳng. Nghe lại và đếm bốn
                      phách.
                    </p>
                  </details>
                ))}
                {listen}
              </>
            }
          />
          <Route
            path="/practice/clap"
            element={<Editor data={data} store={store} refresh={reload} />}
          />
          <Route path="*" element={<Navigate to="/today" replace />} />
          <Route
            path="/practice/triad"
            element={<Roll key="triad" kind="triad" refresh={reload} />}
          />
          <Route
            path="/practice/bass"
            element={<Roll key="bass" kind="bass" refresh={reload} />}
          />
          <Route
            path="/progress/calendar"
            element={<Calendar refresh={reload} />}
          />
          <Route
            path="/learn/course"
            element={<Course lessons={data.lessons} refresh={reload} />}
          />
          <Route
            path="/learn/start"
            element={<FirstSession lessons={data.lessons} refresh={reload} />}
          />
          <Route path="/studio/portfolio" element={<Portfolio />} />
        </Routes>
      </main>
    </>
  );
}
const steps = ["Nghe mẫu", "Tự làm", "So sánh", "Sửa", "Kết quả"];
function Editor({
  data,
  store,
  refresh,
}: {
  data: Library;
  store: Store;
  refresh: () => void;
}) {
  const { play, playing, stop, position } = usePlayer();
  const [draft, setDraft] = useState(data.draft),
    [status, setStatus] = useState(""),
    [result, show] = useState(data.results[0]),
    [busy, wait] = useState(false);
  const { score } = draft;
  const index = score.notes.map((n) => n.track).lastIndexOf("Clap");
  const attempt = useRef("");
  const [history, record] = useState<number[]>([]);
  const [future, redo] = useState<number[]>([]);
  const [drag, preview] = useState<number>();
  const pointer = useRef<number | undefined>(undefined);
  const previous = data.results[draft.step === 4 ? 1 : 0];
  useEffect(() => {
    const lane = document.querySelector(".scroll");
    const note = lane?.querySelectorAll(".Clap");
    if (lane && note?.length) {
      const rect = note[note.length - 1].getBoundingClientRect();
      const area = lane.getBoundingClientRect();
      if (rect.right > area.right || rect.left < area.left + 3)
        lane.scrollLeft += rect.left - area.left - area.width * 0.6;
    }
  }, [score]);
  const step = score.ppq / 4,
    current = score.notes[index].tick / step;
  async function save(next: Score, phase: number, keepPlaying = false) {
    if (busy) return;
    if (!keepPlaying) stop();
    attempt.current = "";
    const d = { ...draft, score: next, step: phase };
    setDraft(d);
    wait(true);
    setStatus("Đang lưu…");
    try {
      setDraft(await store.save(d));
      setStatus("Đã lưu nháp");
      refresh();
    } catch (e) {
      setStatus(
        e instanceof Error && e.message === "conflict"
          ? "Xung đột bản nháp"
          : "Chưa lưu",
      );
    } finally {
      wait(false);
    }
  }
  function shift(i: number) {
    if (i >= 0 && i <= 15 && i !== current && !busy) {
      record([...history.slice(-99), current]);
      redo([]);
      void save(move(score, index, i * step), 1);
    }
  }
  function travel(back: boolean) {
    const stack = back ? history : future;
    if (!stack.length || busy) return;
    record(back ? history.slice(0, -1) : [...history, current]);
    redo(back ? [...future, current] : future.slice(0, -1));
    void save(move(score, index, stack[stack.length - 1] * step), 1);
  }
  async function submit() {
    stop();
    wait(true);
    try {
      attempt.current ||= crypto.randomUUID();
      const r = await store.submit(attempt.current, draft);
      show(r);
      setDraft({ ...draft, step: 4, revision: r.revision });
      refresh();
      setStatus("Đã lưu kết quả");
    } catch (e) {
      setStatus(
        e instanceof Error && e.message === "conflict"
          ? "Xung đột bản nháp"
          : "Lỗi nộp bài · Thử lại",
      );
    } finally {
      wait(false);
    }
  }
  function player(name: string, s: Score) {
    return (
      <button
        className={playing === name ? "on" : ""}
        aria-pressed={playing === name}
        onClick={() => {
          play(s, name);
          if (
            name === "Bản của tôi" &&
            draft.step === 1 &&
            status === "Đã lưu nháp"
          )
            void save(score, 2, true);
        }}
      >
        {playing === name ? <Square /> : <Play />}
        {name}
      </button>
    );
  }
  return (
    <>
      <Link to="/today">
        <ArrowLeft />
        Hôm nay
      </Link>
      <h1>{title}</h1>
      <div className="steps">
        {steps.map((name, i) => (
          <span key={name} aria-current={i === draft.step ? "step" : undefined}>
            {i + 1}. {name}
          </span>
        ))}
      </div>
      <p>
        Clap là tiếng vỗ tay. Nghe xem tiếng thứ hai có rơi đúng phách 4 không.
      </p>
      <div className="tools">
        {player("Nghe mẫu", data.target)}
        {player("Bản của tôi", score)}
        {previous && player("Lần trước", previous.score)}
        <small>{score.bpm} BPM · 4/4</small>
      </div>
      <section>
        <div className="tools">
          <b>PIANO ROLL</b>
          <small role="status">{status}</small>
          {status === "Chưa lưu" && (
            <button onClick={() => save(score, draft.step)}>Thử lại</button>
          )}
        </div>
        {status === "Xung đột bản nháp" && (
          <button onClick={() => location.reload()}>
            Bỏ thay đổi ở tab này và tải bản đã lưu
          </button>
        )}
        <div className="beatEditor">
          <div className="trackNames">
            <small>Kick</small>
            <small>Clap</small>
          </div>
          <div className="scroll">
            <div className="grid">
              {Array.from({ length: 16 }, (_, i) => (
                <small key={i}>{i + 1}</small>
              ))}
              {["Kick", "Clap"].map((track) => (
                <div className="lane" key={track}>
                  {Array.from({ length: 16 }, (_, i) => {
                    const note = score.notes.find(
                      (n, j) =>
                        n.track === track &&
                        (j === index && drag !== undefined
                          ? drag * step
                          : n.tick) ===
                          i * step,
                    );
                    const selected = track === "Clap" && current === i;
                    return (
                      <button
                        key={i}
                        disabled={track === "Kick" || busy}
                        aria-label={track + " bước " + (i + 1)}
                        aria-pressed={!!note}
                        className={note ? track : ""}
                        style={
                          selected
                            ? { touchAction: "none", cursor: "grab" }
                            : undefined
                        }
                        onPointerDown={(e) => {
                          if (!selected || e.button !== 0) return;
                          pointer.current = e.pointerId;
                          e.currentTarget.setPointerCapture(e.pointerId);
                          e.currentTarget.focus({ preventScroll: true });
                        }}
                        onPointerMove={(e) => {
                          if (pointer.current !== e.pointerId) return;
                          const rect = e.currentTarget.getBoundingClientRect();
                          preview(
                            Math.min(
                              15,
                              Math.max(
                                0,
                                current +
                                  Math.round(
                                    (e.clientX - rect.left - rect.width / 2) /
                                      (rect.width + 3),
                                  ),
                              ),
                            ),
                          );
                        }}
                        onPointerCancel={() => {
                          pointer.current = undefined;
                          preview(undefined);
                        }}
                        onPointerUp={(e) => {
                          if (pointer.current !== e.pointerId) return;
                          pointer.current = undefined;
                          if (drag !== undefined) shift(drag);
                          preview(undefined);
                        }}
                        onKeyDown={(e) => {
                          if (e.key === "Escape") {
                            pointer.current = undefined;
                            preview(undefined);
                          }
                          if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                            e.preventDefault();
                            shift(current + (e.key === "ArrowLeft" ? -1 : 1));
                          }
                        }}
                        onClick={() => shift(i)}
                      >
                        {note && "●"}
                      </button>
                    );
                  })}
                </div>
              ))}
              {playing && (
                <i
                  style={{
                    left: position * 100 + "%",
                  }}
                />
              )}
            </div>
          </div>
        </div>
        <div className="tools">
          <button
            aria-label="Sang trái"
            disabled={busy || current <= 0}
            onClick={() => shift(current - 1)}
          >
            <ChevronLeft />
          </button>
          Clap 2 · Bước {current + 1}
          <button
            aria-label="Sang phải"
            disabled={busy || current >= 15}
            onClick={() => shift(current + 1)}
          >
            <ChevronRight />
          </button>
          <button
            disabled={busy || !history.length}
            onClick={() => travel(true)}
          >
            Hoàn tác
          </button>
          <button
            disabled={busy || !future.length}
            onClick={() => travel(false)}
          >
            Làm lại
          </button>
        </div>
      </section>
      {draft.step === 4 && result ? (
        <section aria-live="polite">
          <h3>
            {result.passed ? (
              <>
                <CheckCircle2 /> Đạt mục tiêu bài này
              </>
            ) : (
              "Cần thử lại"
            )}
          </h3>
          <p>{result.message}</p>
          <p>
            {result.practiced
              ? "Đã luyện"
              : "Chưa có thay đổi mới để tính ngày luyện"}
            {result.xp ? " · +" + result.xp + " XP" : ""}
          </p>
          <p>
            {!previous
              ? "Lần luyện đầu tiên"
              : "Lần trước: " + previous.message}
          </p>
          {previous && (
            <p>
              Độ lệch tuyệt đối của nốt đã sửa:{" "}
              {Math.abs(previous.score.notes[3].tick - 7200) / 4} ms →{" "}
              {Math.abs(score.notes[3].tick - 7200) / 4} ms.
            </p>
          )}
          <p>
            Chỉ xét lưới thẳng của bài này (±10 ms), không đánh giá swing. Nghe
            lại hai bản và đếm bốn phách.
          </p>
          {result.passed ? (
            <Link
              className="cta"
              to={
                data.lessons.some((l) => l.id === "groove")
                  ? "/learn/groove"
                  : "/learn"
              }
            >
              Học bài tiếp theo
            </Link>
          ) : (
            <button className="cta" onClick={() => save(score, 3)}>
              Sửa và nghe lại
            </button>
          )}
        </section>
      ) : (
        <button
          className="cta"
          disabled={
            busy || status === "Chưa lưu" || status === "Xung đột bản nháp"
          }
          onClick={submit}
        >
          Kiểm tra bài <ArrowRight />
        </button>
      )}
      <details>
        <summary>Gợi ý và cách làm trong FL Studio</summary>
        <p>
          Trong Piano Roll, chọn Snap để nốt bám lưới 1/16. Kéo clap thứ hai tới
          bước 13 rồi phát lại. Tên lệnh có thể khác theo phiên bản.
        </p>
      </details>
    </>
  );
}
