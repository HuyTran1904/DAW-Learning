import { RouteFocus } from "./RouteFocus";
import { useLocation } from "react-router-dom";
import { StudioShell, RailDailyTime } from "./StudioShell";
import { TodayWorkspace } from "./TodayWorkspace";
import { ProgressWorkspace } from "./ProgressWorkspace";
import { ClapWorkspace } from "./ClapWorkspace";
import { useEffect, useState, useRef } from "react";
import "./selfstudy.css";
import { FirstSong } from "./FirstSong";
import { Journey, Preview } from "./Journey";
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
import { Navigate, Route, Routes } from "react-router-dom";
const SelfStudy = lazy(async () => ({
  default: (await import("./SelfStudy")).SelfStudy,
}));
const Arranger = lazy(() => import("./Arranger"));
const GuideLab = lazy(() => import("./GuideLab"));
const SoundLab = lazy(() => import("./SoundLab"));
const Foundation = lazy(() => import("./Foundation"));
const Project16 = lazy(() => import("./Project16"));
import type { Library, Store } from "./score";

const title = "Căn nhịp tiếng vỗ tay";
function DailyTime({ todayProp }: { todayProp?: number | null }) {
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
  }, [todayProp]);
  const today = day?.week.find((d) => d.date === day.today);
  const minutes = Math.max(today?.actual ?? 0, todayProp ?? 0),
    goal = today?.budget || 30;
  const tip = `Hôm nay ${minutes}${today?.budget ? " / " + today.budget : ""} phút · Mở lịch học`;
  return <RailDailyTime minutes={minutes} goal={goal} title={tip} />;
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
  return (
    <StudioShell
      data={data}
      pathname={pathname}
      label={label}
      liveAudio={liveAudio}
      error={error}
      onReload={reload}
      dailyTimeSlot={<DailyTime todayProp={data.today} />}
    >
      <RouteFocus />
      <Routes>
        <Route
          path="/today"
          element={
            <TodayWorkspace
              data={data}
              reload={reload}
              clapTitle={title}
            />
          }
        />
        <Route
          path="/learn"
          element={<Journey data={data} refresh={reload} />}
        />
        <Route
          path="/learn/self/:id?"
          element={
            <Suspense fallback={<p role="status">Đang mở giáo trình…</p>}>
              <SelfStudy skills={data.lessons} />
            </Suspense>
          }
        />
        <Route path="/learn/song" element={<FirstSong />} />
        <Route
          path="/learn/:id"
          element={<Preview data={data} refresh={reload} />}
        />
        <Route
          path="/practice"
          element={
            <div className="practiceRouteStage">
              <h1 id="daily" className="srOnlyPracticeTitle">
                Luyện tập hằng ngày
              </h1>
              <Daily data={data} />
            </div>
          }
        />
        <Route
          path="/studio/arrange"
          element={
            <Suspense fallback={<p role="status">Đang mở bản phối…</p>}>
              <Arranger />
            </Suspense>
          }
        />
        <Route
          path="/studio/fl"
          element={
            <Suspense fallback={<p role="status">Đang tải sơ đồ…</p>}>
              <GuideLab />
            </Suspense>
          }
        />
        <Route
          path="/studio/sound"
          element={
            <Suspense fallback={<p role="status">Đang mở phòng nghe…</p>}>
              <SoundLab />
            </Suspense>
          }
        />
        <Route path="/studio" element={<Studio refresh={reload} />} />
        <Route
          path="/studio/analyze"
          element={<Analyzer lessons={data.lessons} />}
        />
        <Route path="/studio/history" element={<History />} />
        <Route path="/studio/compare" element={<Compare />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/practice/ear" element={<Ear />} />
        <Route
          path="/learn/foundation/:tab?"
          element={
            <Suspense fallback={<p>Đang mở phòng học…</p>}>
              <Foundation />
            </Suspense>
          }
        />
        <Route
          path="/learn/try"
          element={
            <Suspense fallback={<p>Đang mở phòng nhịp…</p>}>
              <Project16 kind="beat" />
            </Suspense>
          }
        />
        <Route
          path="/learn/demo"
          element={
            <Suspense fallback={<p>Đang đọc dự án…</p>}>
              <Project16 kind="demo" />
            </Suspense>
          }
        />
        <Route
          path="/learn/brief"
          element={
            <Suspense fallback={<p>Đang đọc đề bài…</p>}>
              <Project16 kind="brief" />
            </Suspense>
          }
        />
        <Route
          path="/studio/free"
          element={
            <Suspense fallback={<p>Đang đọc sổ…</p>}>
              <Project16 kind="free" />
            </Suspense>
          }
        />
        <Route
          path="/studio/paid"
          element={
            <Suspense fallback={<p>Đang đọc sổ…</p>}>
              <Project16 kind="paid" />
            </Suspense>
          }
        />
        <Route path="/studio/stems" element={<Stems />} />
        <Route
          path="/learn/check"
          element={<Diagnostic refresh={reload} />}
        />
        <Route
          path="/progress"
          element={<ProgressWorkspace data={data} refresh={reload} />}
        />
        <Route
          path="/practice/clap"
          element={<ClapWorkspace data={data} store={store} refresh={reload} />}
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
    </StudioShell>
  );
}
