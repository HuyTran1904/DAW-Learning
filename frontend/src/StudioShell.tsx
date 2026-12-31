import type { ReactNode } from "react";
import { Link, NavLink, Route, Routes } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  BookOpen,
  Box,
  ChartNoAxesColumn,
  CircleUserRound,
  Flame,
  Grid2x2,
  Headphones,
  Home,
  Piano,
  SlidersHorizontal,
  TrendingUp,
  Zap,
} from "lucide-react";
import { CommandPalette } from "./CommandPalette";
import { STUDIO_VERSION } from "./version";
import type { Library } from "./models";
import "./styles/studio-shell.css";

const RAIL_TABS = [
  ["today", "Hôm nay", "Hôm nay · Phiên học & Khởi động", Home, "today"],
  ["learn", "Học tập", "Tự học & Lộ trình 65 kỹ năng", BookOpen, "harmony"],
  ["practice", "Luyện tập", "Phòng tập ABX · EQ · Trống", Headphones, "rhythm"],
  ["studio", "Studio", "Mix Studio · Coach & Analyzer", SlidersHorizontal, "mix"],
  ["progress", "Tiến độ", "Dự án & Lịch sử luyện tập", TrendingUp, "vault"],
] as const;

const QUICK_TOOLS = [
  ["/studio/compare", "Đối chiếu A/B & ABX", Activity],
  ["/practice/clap", "Nhịp & Lưới 16 bước", Grid2x2],
  ["/practice/triad", "Piano Roll & Hòa âm", Piano],
  ["/studio/analyze", "Đo phổ & AI MixCoach", ChartNoAxesColumn],
] as const;

export function StudioShell({
  data,
  pathname,
  label,
  liveAudio,
  error,
  onReload,
  dailyTimeSlot,
  children,
}: {
  data: Library;
  pathname: string;
  label: string;
  liveAudio: string;
  error: boolean;
  onReload: () => void;
  dailyTimeSlot: ReactNode;
  children: ReactNode;
}) {
  const doneLessons = data.lessons.filter((l) => l.steps === 3).length;
  const isToday = pathname === "/today" || pathname === "/";
  const isLearn = pathname === "/learn";
  const localExercise = pathname.startsWith("/learn/foundation") || pathname === "/learn/try";
  const isPractice = pathname === "/practice";
  const isLockedStage =
    isLearn ||
    isPractice ||
    pathname === "/studio/analyze" ||
    pathname === "/practice/triad" ||
    pathname === "/practice/bass";

  const activeBpm = data.draft.score.bpm || 100;
  const domainHint = pathname.startsWith("/studio/analyze")
    ? "MIX / EQ"
    : pathname.startsWith("/practice")
      ? "RHYTHM / ABX"
      : pathname.startsWith("/learn")
        ? "SKILL MAP"
        : "STUDIO";

  return (
    <>
      <aside className="sidebar studioRail" aria-label="Điều hướng Studio">
        <strong
          className="studioRailBrand"
          title={"DAW Learning · Studio " + STUDIO_VERSION}
        >
          <svg viewBox="0 0 32 32" aria-hidden="true">
            <rect x="6" y="13" width="3.4" height="11" rx="1.7" fill="#38BDF8" />
            <rect x="12" y="7" width="3.4" height="17" rx="1.7" fill="#06B6D4" />
            <rect x="18" y="11" width="3.4" height="13" rx="1.7" fill="#A855F7" />
            <circle cx="25" cy="21.5" r="2.2" fill="#EC4899" />
          </svg>
          <span>
            DAW LEARNING<small>{STUDIO_VERSION}</small>
          </span>
        </strong>

        <nav className="studioRailNav" aria-label="Khu vực chính">
          {RAIL_TABS.map(([path, name, tip, Icon, domain]) => (
            <NavLink
              key={path}
              to={"/" + path}
              data-domain={domain}
              title={tip}
            >
              <Icon />
              <span>{name}</span>
            </NavLink>
          ))}
        </nav>

        <div className="practiceExtras" aria-label="Công cụ nhanh">
          <small className="railToolLabel" aria-hidden="true">
            TOOLS
          </small>
          {QUICK_TOOLS.map(([to, title, Icon]) => (
            <Link key={to} to={to} title={title} aria-label={title}>
              <Icon />
              <span className="railTooltipText" aria-hidden="true">
                {title}
              </span>
            </Link>
          ))}
          {dailyTimeSlot}
        </div>
      </aside>

      <main
        tabIndex={-1}
        className={"studioMain" + (isLockedStage ? " lockedStage" : "")}
      >
        <header className="studioTopBar">
          <span className="chapter">
            <span className="module">
              <Box />
              <span className="topSessionMeta">
                <span className="topSessionTitle">
                  <Routes>
                    <Route
                      path="/practice"
                      element="Phòng tập hằng ngày · ABX EQ & Drum Lab"
                    />
                    <Route
                      path="/learn/self/*"
                      element="Tự học · FL Studio (350 bài)"
                    />
                    <Route path="/learn/try" element="Tự làm nhạc · Bốn ô nhịp" />
                    <Route path="/learn/foundation/*" element="Nền tảng · Tự làm nhạc" />
                    <Route path="/learn/demo" element="Tự làm nhạc · Demo" />
                    <Route
                      path="/learn/brief"
                      element="Thực hành · Phối cho ca sĩ"
                    />
                    <Route path="/studio/free" element="Portfolio · Hợp tác" />
                    <Route
                      path="/studio/paid"
                      element="Portfolio · Việc trả phí"
                    />
                    <Route path="/learn" element="Lộ trình · Bản đồ 65 kỹ năng" />
                    <Route path="/progress" element="Dự án & Nhật ký luyện tập" />
                    <Route
                      path="/practice/clap"
                      element={<>Nhịp cơ bản · Bước {data.draft.step + 1}/5</>}
                    />
                    <Route
                      path="/studio"
                      element="Mix Studio · Phòng thực hành DAW"
                    />
                    <Route
                      path="/studio/arrange"
                      element="Studio · Phối theo từng bè"
                    />
                    <Route
                      path="/studio/sound"
                      element="Studio · Phòng nghe nhạc cụ"
                    />
                    <Route
                      path="/studio/fl"
                      element="Studio · Thực hành FL Studio"
                    />
                    <Route
                      path="/studio/analyze"
                      element="Mix Studio · AI MixCoach & Analyzer"
                    />
                    <Route
                      path="/studio/compare"
                      element="Studio · Đối chiếu A/B và ABX"
                    />
                    <Route
                      path="/studio/stems"
                      element="Studio · Phân tích stem"
                    />
                    <Route
                      path="/studio/history"
                      element="Studio · Lịch sử dự án"
                    />
                    <Route
                      path="/studio/portfolio"
                      element="Studio · Portfolio và bàn giao"
                    />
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
                </span>
                {pathname.startsWith("/learn/self") ? (
                  <small className="topProgressPill">
                    Tự học chuyên sâu · 350 bài
                  </small>
                ) : (
                  <small className="topProgressPill">
                    <span>
                      {doneLessons}/{data.lessons.length} bài đủ bước
                    </span>
                    <progress
                      aria-label="Tiến độ lộ trình"
                      max={data.lessons.length}
                      value={doneLessons}
                    />
                  </small>
                )}
              </span>
            </span>
          </span>

          {liveAudio ? (
            <span className="liveAudioPill" aria-hidden="true">
              <span className="eqBars">
                <i />
                <i />
                <i />
              </span>
              {liveAudio}
            </span>
          ) : (
            !isToday && !localExercise && (
              <span className="studioTelemetryBar" aria-hidden="true">
                <i className="teleDot" />
                <strong>{activeBpm.toFixed(1)} BPM</strong>
                <span className="teleSep">·</span>
                <span>C Maj</span>
                <span className="teleSep">·</span>
                <span>{domainHint}</span>
              </span>
            )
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

          {pathname !== "/studio/analyze" ? (
            <Link className="topQuickAction" to="/studio/analyze">
              <span>Mix Coach</span>
              <ArrowRight />
            </Link>
          ) : (
            <Link className="topQuickAction" to="/practice">
              <span>Phòng tập</span>
              <ArrowRight />
            </Link>
          )}

          <Link className="topProfileBtn" to="/profile">
            <CircleUserRound />
            <small title={label}>Hồ sơ</small>
          </Link>
        </header>

        <div className="studioScrollViewport">
          {error && (
            <div role="alert">
              Chưa cập nhật tiến độ{" "}
              <button onClick={onReload}>Thử tải tiến độ</button>
            </div>
          )}
          {children}
        </div>

        <div className="studioShortcutStrip" aria-hidden="true">
          <div className="shortcutGroup">
            {isToday ? (
              <>
                <span className="shortcutItem">
                  <kbd>Space</kbd> Phát/Dừng mẫu
                </span>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd>
                  <kbd>3</kbd> Nguồn A/B/X
                </span>
                <span className="shortcutItem">
                  <kbd>M</kbd> Tắt tiếng
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : isLearn ? (
              <>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd> Bản đồ / Danh sách
                </span>
                <span className="shortcutItem">
                  <kbd>↑↓←→</kbd> Chọn kỹ năng
                </span>
                <span className="shortcutItem">
                  <kbd>/</kbd> Tìm bài
                </span>
                <span className="shortcutItem">
                  <kbd>Enter</kbd> Mở bài học
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : isPractice ? (
              <>
                <span className="shortcutItem">
                  <kbd>Space</kbd> Phát/Dừng
                </span>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd>
                  <kbd>3</kbd> Nguồn A/B/X
                </span>
                <span className="shortcutItem">
                  <kbd>L</kbd> Lặp đoạn
                </span>
                <span className="shortcutItem">
                  <kbd>A–C</kbd> 12-Pad Trống
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : (
              <>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh Studio
                </span>
                <span className="shortcutItem">
                  <kbd>Esc</kbd> Đóng / Dừng phát
                </span>
              </>
            )}
          </div>
          <span className="localDspPill">
            DSP CỤC BỘ{" "}
            <span className="dspSub">· {localExercise ? "" : "48 kHz · "}WEB AUDIO</span>
          </span>
        </div>
      </main>
    </>
  );
}

export function RailDailyTime({
  minutes,
  title,
}: {
  minutes: number;
  title: string;
}) {
  return (
    <Link
      className="timeToday"
      to="/progress/calendar"
      title={title}
      aria-label={`Hôm nay ${minutes} phút · Mở lịch học`}
    >
      <span className="railTimeCircle">{minutes}P</span>
      <small>Hôm nay</small>
    </Link>
  );
}
