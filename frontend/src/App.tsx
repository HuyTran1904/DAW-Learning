import {ClapCheck,inCheck} from "./ClapCheck";
import { STUDIO_VERSION } from "./version";
import { nextAction } from "./plan";
import { RouteFocus } from "./RouteFocus";
import { useLocation } from "react-router-dom";
import { StudioRibbon } from "./StudioRibbon";
import { CommandPalette } from "./CommandPalette";
import { Cover } from "./Cover";
import {
  RadialGauge,
  HeroGrooveStrip,
  AtelierLoungeBento,
  WeeklyHeatStrip,
  DomainMasteryGrid,
} from "./ProgressShowcase";
import { useEffect, useState, useRef } from "react";
import { StudyHome } from "./StudyHome";
import "./selfstudy.css";
import { FirstSong } from "./FirstSong";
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
import { lazy, Suspense } from "react";
import { Studio } from "./Studio";
import { NavLink, Link, Navigate, Route, Routes } from "react-router-dom";
const SelfStudy=lazy(async()=>({default:(await import("./SelfStudy")).SelfStudy}));
const Arranger=lazy(()=>import("./Arranger"));
const GuideLab=lazy(()=>import("./GuideLab"));
const SoundLab=lazy(()=>import("./SoundLab"));
const Project16=lazy(()=>import("./Project16"));
import {
  AudioLines,
  Box,
  Flame,
  Zap,
  CalendarDays,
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
const title = "Căn nhịp tiếng vỗ tay";
function ClapHeroCard({
  reviewClap,
  active,
  draftStep,
  expectedMinutes,
  latestMessage,
  clapCell,
  launch,
  targetScore,
  draftScore,
}: {
  reviewClap: boolean;
  active: boolean;
  draftStep: number;
  expectedMinutes?: number;
  latestMessage?: string;
  clapCell: number;
  launch: React.ReactNode;
  targetScore: Score;
  draftScore: Score;
}) {
  const { play, playing, position, level, deviceError } = usePlayer();
  const reveal=active && draftStep===4 && !inCheck();
  return (
    <section className="hero atelierHeroSplit">
      <div className="heroMainPane">
        <b>
          {reviewClap
            ? "ĐẾN HẠN ÔN"
            : active
              ? "TIẾP TỤC · BƯỚC " + (draftStep + 1)
              : "BÀI LUYỆN NHỊP"}{" "}
          ·{" "}
          {expectedMinutes ? expectedMinutes + " PHÚT · " : ""}
          100.0 BPM
        </b>
        <h2>{title}</h2>
        <p>
          {reveal ? latestMessage : "Nghe một vòng và so tiếng vỗ tay thứ hai với phách cuối."}
        </p>
        {reveal && <HeroGrooveStrip
          score={active && !reviewClap ? draftScore : targetScore}
          playing={!!playing}
          position={position}
        />}
        <div className="tools heroFooterBar">
          {launch}
          <Link to="/practice/clap?mode=listen">Tự kiểm bằng tai</Link>
          <button
            className="ghostListenBtn"
            aria-pressed={!!playing}
            onClick={() => play(targetScore, "Mẫu", true)}
          >
            {playing ? "Dừng mẫu" : "Nghe mẫu"}
          </button>
          {deviceError && <p role="alert">{deviceError}</p>}
          {expectedMinutes && (
            <small className="heroDurationTag" aria-hidden="true">
              {expectedMinutes}:00
            </small>
          )}
        </div>
      </div>
      <Cover
        active={!!playing}
        position={position}
        level={level}
        mode={reveal?"clap":"lesson"}
        offsetMs={reveal?(clapCell-13)*150:0}
      />
    </section>
  );
}
function HomeListen({
  score,
  label = "Nghe mẫu",
}: {
  score: Score;
  label?: string;
}) {
  const { play, playing, deviceError } = usePlayer();
  return (
    <button aria-pressed={!!playing} onClick={() => play(score, "Mẫu", false)}>
      {deviceError || (playing ? "Dừng mẫu" : label)}
    </button>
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
    [error, fail] = useState(false),
    [liveAudio, setLiveAudio] = useState("");
  useEffect(() => {
    function onAudio(e: Event) {
      const detail = (e as CustomEvent<{ active: boolean; label?: string }>)
        .detail;
      setLiveAudio(detail?.active ? detail.label || "Đang phát" : "");
    }
    window.addEventListener("daw-audio-state", onAudio);
    return () => window.removeEventListener("daw-audio-state", onAudio);
  }, []);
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
  const { pathname } = useLocation();
  useEffect(() => {
    reload();
  }, [store, pathname]);
  useEffect(() => {
    let timer = 0;
    function schedule() {
      const day = 86400000;
      timer = window.setTimeout(
        () => {
          reload();
          schedule();
        },
        day - ((Date.now() + 7 * 3600000) % day) + 100,
      );
    }
    schedule();
    window.addEventListener("focus", reload);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener("focus", reload);
    };
  }, [store]);
  if (!data)
    return (
      <main tabIndex={-1}>
        <RouteFocus />
        {error ? (
          <button onClick={reload}>Không mở được thư viện · Thử lại</button>
        ) : (
          "Đang mở phòng học…"
        )}
      </main>
    );
  const active = data.draft.revision > 0;
  const plan = nextAction(data);
  const due = data.lessons.find((l) => l.due);
  const reviewClap = plan.kind === "review";
  const nextLesson = "lesson" in plan ? plan.lesson : undefined;
  const free = plan.to === "/practice";
  const intent = plan.kind === "listen" ? { advance: true } : null;
  const latest = inCheck()?undefined:data.results[0];
  const { clap_today, eq_today, eq_correct, eq_total } = data.rewards;
  const completed = Number(clap_today) + eq_today;
  const remaining = 3 - eq_today;
  const nextStep =
    completed === 4
      ? "Đã xong khởi động. Mở lại sản phẩm khi sẵn sàng."
      : !clap_today
        ? "Đặt tiếng vỗ tay thứ hai vào phách 4."
        : "Còn " +
          remaining +
          " lượt nghe. Đúng hay sai đều tính khi đã phát đủ ba bản.";
  const previousResult = data.results[1];
  const expectedMinutes = data.lessons.find(
    (l) => l.id === "midi_edit",
  )?.minutes;
  const launch = (
    <Link className="cta" to={plan.to} state={intent}>
      {plan.label}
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
      <aside className="sidebar">
        <strong className="atelierBrand">
          <svg viewBox="0 0 40 40" aria-hidden="true">
            <circle
              cx="20"
              cy="20"
              r="17.5"
              fill="#0f0f12"
              stroke="#d6b27c"
              strokeOpacity="0.65"
              strokeWidth="1.3"
            />
            <line x1="13" y1="24" x2="13" y2="17" stroke="#d6b27c" strokeWidth="2" strokeLinecap="round" />
            <line x1="17.6" y1="26" x2="17.6" y2="12" stroke="#f4f4f6" strokeWidth="2" strokeLinecap="round" />
            <line x1="22.3" y1="25" x2="22.3" y2="15" stroke="#d6b27c" strokeWidth="2" strokeLinecap="round" />
            <line x1="27" y1="23" x2="27" y2="18" stroke="#a1a1aa" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <span>
            DAW LEARNING<small title={"Studio " + STUDIO_VERSION}>ATELIER</small>
          </span>
        </strong>
        <small className="sidebarLabel navGroupLabel">Điều hướng</small>
        <nav>
          {tabs.map(([path, name, Icon]) => (
            <NavLink key={path} to={"/" + path}>
              <Icon />
              {name}
            </NavLink>
          ))}
        </nav>
        <div className="practiceExtras">
          <small className="sidebarLabel">Công cụ Studio</small>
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
          <DailyTime key={data.today} />
        </div>
      </aside>
      <main tabIndex={-1}>
        <RouteFocus />
        {error && (
          <div role="alert">
            Chưa cập nhật tiến độ{" "}
            <button onClick={reload}>Thử tải tiến độ</button>
          </div>
        )}
        <header>
          <span className="chapter">
            <span className="module">
              <Box />
              <span>
                <Routes>
                  <Route
                    path="/practice"
                    element="Luyện tập hằng ngày · Luyện tai"
                  />
                  <Route path="/learn/self/*" element="Tự làm nhạc · FL Studio" />
                  <Route path="/learn/try" element="Tự làm nhạc · Bốn ô nhịp" />
                  <Route path="/learn/demo" element="Tự làm nhạc · Demo" />
                  <Route path="/learn/brief" element="Thực hành · Phối cho ca sĩ" />
                  <Route path="/studio/free" element="Portfolio · Hợp tác" />
                  <Route path="/studio/paid" element="Portfolio · Việc trả phí" />
                  <Route path="/learn" element="Phòng học · Lộ trình" />
                  <Route path="/progress" element="Phòng học · Nhật ký" />
                  <Route
                    path="/practice/clap"
                    element={<>Nhịp cơ bản · Bước {data.draft.step + 1}/5</>}
                  />
                  <Route path="/studio" element="Studio · Phòng thực hành" />
                  <Route path="/studio/arrange" element="Studio · Phối theo từng bè" />
                  <Route path="/studio/sound" element="Studio · Phòng nghe nhạc cụ" />
                  <Route path="/studio/fl" element="Studio · Thực hành FL Studio" />
                  <Route path="/studio/analyze" element="Studio · AI Coach" />
                  <Route path="/studio/compare" element="Studio · Đối chiếu A/B và ABX" />
                  <Route path="/studio/stems" element="Studio · Phân tích stem" />
                  <Route path="/studio/history" element="Studio · Lịch sử dự án" />
                  <Route path="/studio/portfolio" element="Studio · Portfolio và bàn giao" />
                  <Route
                    path="*"
                    element={
                      <>
                        Phòng học ·{" "}
                        {data.lessons.find((l) => l.id === data.resume)
                          ?.title || "Nhạc nền tảng"}
                      </>
                    }
                  />
                </Routes>
                {pathname.startsWith("/learn/self")?<small>Tự học chuyên sâu · 350 bài</small>:<small>
                  {data.lessons.filter((l) => l.steps === 3).length}/
                  {data.lessons.length} bài đủ bước{" "}
                  <progress
                    aria-label="Tiến độ lộ trình"
                    max={data.lessons.length}
                    value={data.lessons.filter((l) => l.steps === 3).length}
                  />
                </small>}
              </span>
            </span>
          </span>
          {liveAudio && (
            <span className="liveAudioPill" aria-hidden="true">
              <span className="eqBars">
                <i />
                <i />
                <i />
              </span>
              {liveAudio}
            </span>
          )}
          <CommandPalette lessons={data.lessons} />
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
                <div className="loungeTopBar">
                  <div>
                    <small className="loungeEyebrow" aria-hidden="true">
                      PRIVATE STUDIO LOUNGE · HÔM NAY
                    </small>
                    <h1>Hôm nay</h1>
                  </div>
                </div>
                <StudyHome data={data} />
                <div className="todayGrid">
                  {nextLesson || free ? (
                    <section className="hero atelierHeroSplit">
                      <div className="heroMainPane">
                        <b>
                          {nextLesson
                            ? "BÀI BỔ TRỢ · " +
                              nextLesson.minutes +
                              " PHÚT · " +
                              nextLesson.steps +
                              "/3 BƯỚC"
                            : "TỰ LUYỆN · CONSOLE ABX"}
                        </b>
                        <h2>
                          {nextLesson?.title ||
                            (intent
                              ? "Phân biệt EQ · " + eq_today + "/3 lượt"
                              : "Chọn thử thách tiếp theo")}
                        </h2>
                        <p>
                          {nextLesson?.objective ||
                            "Nghe A và B rồi tìm bản giống X."}
                        </p>
                        {launch}
                      </div>
                      <Cover mode="lesson" />
                    </section>
                  ) : (
                    <ClapHeroCard
                      reviewClap={reviewClap}
                      active={active}
                      draftStep={data.draft.step}
                      expectedMinutes={expectedMinutes}
                      latestMessage={data.results[0]?.message}
                      clapCell={1 + (data.draft.score.notes[3]?.tick ?? 0) / 600}
                      launch={launch}
                      targetScore={data.target}
                      draftScore={data.draft.score}
                    />
                  )}
                  <section className="plan atelierPlanCard">
                    <h2>Khởi động tai và nhịp</h2>
                    <div className="planRingBanner">
                      <RadialGauge
                        value={completed}
                        max={4}
                        tone="gold"
                        label={`${completed}/4`}
                      />
                      <div>
                        <strong>{completed * 25}% khởi động</strong>
                        <p className="planTip">{nextStep}</p>
                      </div>
                    </div>
                    <progress
                      aria-label="Số bước luyện hôm nay"
                      value={completed}
                      max={4}
                    />
                    <Link
                      to="/practice/clap"
                      className={data.rewards.clap_today ? "planDone" : ""}
                    >
                      <span>Sửa đúng clap</span>
                      <b>{data.rewards.clap_today ? "✓ 1/1" : "0/1"}</b>
                    </Link>
                    <Link
                      to="/practice"
                      state={{ advance: true }}
                      className={data.rewards.eq_today === 3 ? "planDone" : ""}
                    >
                      <span>Luyện nghe EQ · ABX</span>
                      <b>
                        {data.rewards.eq_today === 3 ? "✓ " : ""}
                        {data.rewards.eq_today}/3
                      </b>
                    </Link>
                    {data.rewards.review && (
                      <Link to="/practice/clap">
                        <span>
                          {data.rewards.review_due
                            ? "Đến hạn ôn clap"
                            : "Lịch ôn clap"}{" "}
                          · {data.rewards.review}
                        </span>
                      </Link>
                    )}
                    {due && due.id !== nextLesson?.id && (
                      <Link to={"/learn/" + due.id}>Ôn · {due.title}</Link>
                    )}
                    <small>Tự ghi hôm nay · {data.today ?? 0} phút</small>
                    <Journal data={data} refresh={reload} />
                  </section>
                </div>
                {latest && (
                  <section className="recap">
                    <div>
                      <b>Clap thứ hai · Lần nộp gần nhất</b>
                      <p>
                        {previousResult &&
                          "Độ lệch " +
                            Math.abs(
                              previousResult.score.notes[3].tick - 7200,
                            ) /
                              4 +
                            " ms → " +
                            Math.abs(latest.score.notes[3].tick - 7200) / 4 +
                            " ms. "}
                        {latest.message}
                      </p>
                      <small>
                        {latest.passed
                          ? "Chỉ xét nhịp thẳng trong bài này."
                          : "Đếm bốn phách và đặt tiếng thứ hai vào ô 13."}
                      </small>
                    </div>
                    <HomeListen score={latest.score} label="Nghe lại" />
                    <Link to="/practice/clap">
                      {latest.passed ? "Xem kết quả" : "Sửa bài"}{" "}
                      <ChevronRight />
                    </Link>
                  </section>
                )}
                {data.resume && !nextLesson && data.resume !== due?.id && (
                  <Link className="row" to={"/learn/" + data.resume}>
                    Tiếp tục ·{" "}
                    {data.lessons.find((l) => l.id === data.resume)?.title}
                    <ChevronRight />
                  </Link>
                )}
                <AtelierLoungeBento
                  latest={latest}
                  streak={data.rewards.streak}
                />
                <div className="homeLinks atelierCompactLinks">
                  <Link to="/progress/calendar" className="row">
                    <CalendarDays />
                    Lịch học ngày và tuần <ChevronRight />
                  </Link>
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
                </div>
                <History latest />
              </>
            }
          />
          <Route
            path="/learn"
            element={<Journey data={data} refresh={reload} />}
          />
          <Route path="/learn/self/:id?" element={<Suspense fallback={<p role="status">Đang mở giáo trình…</p>}><SelfStudy skills={data.lessons}/></Suspense>}/>
          <Route
            path="/learn/song" element={<FirstSong />}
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
                <Link className="row" to="/studio/sound">Phòng nghe nhạc cụ · A/B/X</Link>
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
          <Route path="/studio/arrange" element={<Suspense fallback={<p role="status">Đang mở bản phối…</p>}><Arranger/></Suspense>} />
          <Route path="/studio/fl" element={<Suspense fallback={<p role="status">Đang tải sơ đồ…</p>}><GuideLab/></Suspense>} />
          <Route path="/studio/sound" element={<Suspense fallback={<p role="status">Đang mở phòng nghe…</p>}><SoundLab/></Suspense>} />
          <Route path="/studio" element={<Studio refresh={reload} />} />
          <Route
            path="/studio/analyze"
            element={<Analyzer lessons={data.lessons} />}
          />
          <Route path="/studio/history" element={<History />} />
          <Route path="/studio/compare" element={<Compare />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/practice/ear" element={<Ear />} />
          <Route path="/learn/try" element={<Suspense fallback={<p>Đang mở phòng nhịp…</p>}><Project16 kind="beat"/></Suspense>}/>
          <Route path="/learn/demo" element={<Suspense fallback={<p>Đang đọc dự án…</p>}><Project16 kind="demo"/></Suspense>}/>
          <Route path="/learn/brief" element={<Suspense fallback={<p>Đang đọc đề bài…</p>}><Project16 kind="brief"/></Suspense>}/>
          <Route path="/studio/free" element={<Suspense fallback={<p>Đang đọc sổ…</p>}><Project16 kind="free"/></Suspense>}/>
          <Route path="/studio/paid" element={<Suspense fallback={<p>Đang đọc sổ…</p>}><Project16 kind="paid"/></Suspense>}/>
          <Route path="/studio/stems" element={<Stems />} />
          <Route
            path="/learn/check"
            element={<Diagnostic refresh={reload} />}
          />
          <Route
            path="/progress"
            element={
              <>
                <StudioRibbon kind="progress" title="Tiến độ" />
                <div className="progressCards">
                  <section>
                    <div className="cardHeadGauge">
                      <h2>
                        <CalendarDays /> Khởi động tai và nhịp hôm nay
                      </h2>
                      <RadialGauge
                        value={completed}
                        max={4}
                        tone="cyan"
                        label={`${completed}/4`}
                      />
                    </div>
                    <p>
                      {completed}/4 bước khởi động · {data.today ?? 0} phút tự ghi
                    </p>
                    <progress
                      aria-label="Bước luyện hôm nay"
                      value={completed}
                      max={4}
                    />
                    <small>{nextStep}</small>
                    <small>
                      4 bước luyện mỗi ngày khác với 65 bài trong lộ trình.
                    </small>
                    <Link to={plan.to} state={intent}>
                      {plan.label}
                      <ChevronRight />
                    </Link>
                  </section>
                  <section>
                    <div className="cardHeadGauge">
                      <h2>
                        <AudioLines /> Phân biệt EQ
                      </h2>
                      <RadialGauge
                        value={eq_correct}
                        max={Math.max(1, eq_total)}
                        tone="violet"
                        label={
                          eq_total
                            ? `${Math.round((eq_correct / eq_total) * 100)}%`
                            : "–"
                        }
                      />
                    </div>
                    <p>
                      {eq_total
                        ? eq_correct + "/" + eq_total + " lượt đúng"
                        : "Chưa có lượt chấm"}
                    </p>
                    <small>
                      Từ đầu · Chỉ xét mẫu EQ này.{" "}
                      {eq_total
                        ? "So độ sáng của tiếng vỗ tay ở giây 0,5."
                        : "Phát A, B và X trước khi chọn."}
                    </small>
                    <Link to="/practice" state={{ advance: true }}>
                      Luyện nghe <ChevronRight />
                    </Link>
                  </section>
                  <section>
                    <div className="cardHeadGauge">
                      <h2>
                        <Drum /> Nhịp clap
                      </h2>
                      <RadialGauge
                        value={
                          latest
                            ? Math.max(
                                0,
                                150 -
                                  Math.abs(latest.score.notes[3].tick - 7200) /
                                    4,
                              )
                            : 0
                        }
                        max={150}
                        tone={latest?.passed ? "mint" : "peach"}
                        label={
                          latest
                            ? `${Math.abs(latest.score.notes[3].tick - 7200) / 4}ms`
                            : "–"
                        }
                      />
                    </div>
                    <p>
                      {latest
                        ? "Độ lệch gần nhất · " +
                          Math.abs(latest.score.notes[3].tick - 7200) / 4 +
                          " ms"
                        : "Chưa nộp bài"}
                    </p>
                    <small>
                      {latest?.passed
                        ? "Đạt trong bài này, giới hạn ±10 ms."
                        : "Đếm bốn phách rồi so với mẫu."}{" "}
                      {data.rewards.review &&
                        "Ôn ngày " + data.rewards.review + "."}
                    </small>
                    <Link to="/practice/clap">
                      {latest?.passed ? "Mở lại bài" : "Sửa nhịp"}{" "}
                      <ChevronRight />
                    </Link>
                  </section>
                </div>
                <WeeklyHeatStrip />
                <DomainMasteryGrid lessons={data.lessons} />
                <section className="milestones">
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
                  {!due && (
                    <Link to="/learn">
                      Xem lộ trình <ChevronRight />
                    </Link>
                  )}
                </section>
                <Link to="/progress/calendar" className="row">
                  <CalendarDays />
                  Lịch học và tổng kết tháng <ChevronRight />
                </Link>
                <Link className="row" to="/studio/analyze?history=1">
                  Nhật ký bài nộp Coach · mở theo hồ sơ và dự án{" "}
                  <ChevronRight />
                </Link>
                <Journal data={data} refresh={reload} />
                <section className="rewards">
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
                  <div className="achievementGrid">
                    {[
                      "Thực hành lần đầu",
                      "Ba ngày liên tiếp",
                      "Sửa đúng clap",
                      "Trở lại đúng hẹn",
                    ].map((name) => {
                      const unlocked = data.rewards.achievements.includes(name);
                      return (
                        <div
                          className={
                            "achievement " + (unlocked ? "unlocked" : "locked")
                          }
                          key={name}
                        >
                          {unlocked ? "✓ Đã đạt" : "Chưa đạt"} · {name}
                        </div>
                      );
                    })}
                  </div>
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
  const { play, playing, stop, position, deviceError } = usePlayer();
  const [draft, setDraft] = useState(data.draft),
    [status, setStatus] = useState(""),
    [result, show] = useState(data.results[0]),
    [busy, wait] = useState(false);
  const [checking,check]=useState(()=>new URLSearchParams(location.search).get("mode")==="listen"||inCheck());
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
      requestAnimationFrame(() =>
        document.querySelector<HTMLElement>(".clapFeedback")?.focus(),
      );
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
  if(checking)return <ClapCheck score={score} finish={()=>check(false)}/>;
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
      <button disabled={busy} onClick={()=>{stop();check(true)}}>Tự kiểm bằng tai</button>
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
          <small role="status">{deviceError || status}</small>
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
                <small key={i} className={i % 4 === 0 ? "beatStartLabel" : ""}>
                  {i + 1}
                </small>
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
                    const beatAlt = Math.floor(i / 4) % 2 === 1;
                    const targetGhost =
                      track === "Clap" && i === 12 && current !== 12;
                    return (
                      <button
                        key={i}
                        disabled={track === "Kick" || busy}
                        aria-label={track + " bước " + (i + 1)}
                        aria-pressed={!!note}
                        className={
                          [
                            note ? track : "",
                            beatAlt ? "beatGroupAlt" : "",
                            targetGhost ? "targetBeatGhost" : "",
                          ]
                            .filter(Boolean)
                            .join(" ")
                        }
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
        <div
          className={"timingCaliper " + (current === 12 ? "onBeat" : "offBeat")}
          aria-hidden="true"
        >
          <span className="caliperBadge">
            {current === 12 ? "CHUẨN PHÁCH 4" : "THƯỚC ĐO NHỊP"}
          </span>
          <strong>
            {current === 12
              ? "Độ lệch 0 ms · Khớp phách 4 (Ô 13)"
              : `Lệch ${current > 12 ? "+" : ""}${(current - 12) * 150} ms so với phách 4 (Ô 13)`}
          </strong>
          <small>
            {current === 12
              ? "Nghe lại Bản của tôi để cảm nhận tiếng vỗ tay khóa chặt vào nhịp."
              : current > 12
                ? "Clap 2 đang vào sau phách 4 · Kéo hoặc bấm mũi tên trái về ô 13."
                : "Clap 2 đang vào sớm trước phách 4 · Dịch sang phải về ô 13."}
          </small>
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
        <section className="clapFeedback" aria-live="polite" tabIndex={-1}>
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
          <div className="tools feedbackListen">
            {player("Nghe lại lần nộp", result.score)}
            {previous && player("So với lần trước", previous.score)}
            <small>
              {result.passed
                ? "Nghe lại khi đếm phách, rồi chuyển bài."
                : "Đưa tiếng vỗ tay thứ hai về ô 13 rồi nghe lại."}
            </small>
          </div>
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
          {result.passed && (
            <button
              disabled={busy}
              onClick={() => save(move(score, index, 7800), 0)}
            >
              Làm lại bài clap
            </button>
          )}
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
