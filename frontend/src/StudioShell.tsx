import { useEffect, useState, type ReactNode } from "react";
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
  ["/studio/compare", "Đối chiếu A/B & ABX", Activity, "A/B"],
  ["/practice/clap", "Nhịp & Lưới 16 bước", Grid2x2, ""],
  ["/practice/triad", "Piano Roll & Hòa âm", Piano, ""],
  ["/studio/analyze", "Đo phổ & AI MixCoach", ChartNoAxesColumn, ""],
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
  const isLessonDetail =
    pathname.startsWith("/learn/") &&
    !pathname.startsWith("/learn/self") &&
    !pathname.startsWith("/learn/foundation") &&
    pathname !== "/learn/song" &&
    pathname !== "/learn/try" &&
    pathname !== "/learn/demo" &&
    pathname !== "/learn/brief" &&
    pathname !== "/learn/start" &&
    pathname !== "/learn/check" &&
    pathname !== "/learn/course";
  const localExercise = pathname.startsWith("/learn/foundation") || pathname === "/learn/try";
  const isPractice = pathname === "/practice";
  const isPracticeClap = pathname === "/practice/clap";
  const [practiceTab, setPracticeTab] = useState<
    "abx" | "drum" | "ear" | "chord" | "bass"
  >("abx");
  useEffect(() => {
    function onPracticeTab(e: Event) {
      const next = (e as CustomEvent<{ tab?: string }>).detail?.tab;
      if (
        next === "abx" ||
        next === "drum" ||
        next === "ear" ||
        next === "chord" ||
        next === "bass"
      ) {
        setPracticeTab(next);
      }
    }
    window.addEventListener("daw-practice-tab", onPracticeTab);
    return () => window.removeEventListener("daw-practice-tab", onPracticeTab);
  }, []);
  const isSelfCatalog = pathname === "/learn/self";
  const isStudioWorkstation = pathname === "/studio";
  const isCompare = pathname === "/studio/compare";
  const isProgress = pathname === "/progress";
  const isCalendar = pathname === "/progress/calendar";
  const isLockedStage =
    isLearn ||
    isSelfCatalog ||
    isLessonDetail ||
    isPractice ||
    isPracticeClap ||
    isStudioWorkstation ||
    isCompare ||
    isProgress ||
    isCalendar ||
    pathname === "/studio/analyze" ||
    pathname === "/practice/triad" ||
    pathname === "/practice/bass";

  const activeBpm = isToday ? 108 : data.draft.score.bpm || 100;
  const domainHint = isToday
    ? "HÔM NAY"
    : pathname === "/learn"
      ? "65 KỸ NĂNG"
      : pathname.startsWith("/learn/self")
        ? "SELF STUDY · 350"
        : pathname.startsWith("/learn/foundation")
          ? "NỀN TẢNG FL"
          : pathname === "/learn/song"
            ? "BÀI ĐẦU TIÊN"
            : pathname.startsWith("/learn")
              ? "BÀI KỸ NĂNG"
              : isPracticeClap
                ? "CĂN NHỊP CLAP"
                : pathname.startsWith("/practice")
                  ? "PHÒNG TẬP"
                  : pathname === "/studio/compare"
                    ? "A/B COMPARE"
                    : pathname.startsWith("/studio/analyze")
                      ? "MIX COACH"
                      : pathname.startsWith("/studio")
                        ? "MIX STUDIO"
                        : isCalendar
                          ? "LỊCH HỌC"
                          : pathname.startsWith("/progress")
                            ? "TIẾN ĐỘ"
                            : pathname.startsWith("/profile")
                              ? "HỒ SƠ"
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
              end={path === "studio"}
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
          {QUICK_TOOLS.map(([to, title, Icon, shortTag]) => (
            <NavLink
              key={to}
              to={to}
              end
              className={({ isActive }) =>
                [
                  shortTag ? "hasMiniTag" : "",
                  isActive ? "isToolActive" : "",
                ]
                  .filter(Boolean)
                  .join(" ") || undefined
              }
              title={title}
              aria-label={title}
            >
              <Icon />
              {shortTag && (
                <span className="railToolMiniTag" aria-hidden="true">
                  {shortTag}
                </span>
              )}
              <span className="railTooltipText" aria-hidden="true">
                {title}
              </span>
            </NavLink>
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
                      element="Phòng tập · ABX Lab"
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
                    <Route
                      path="/learn/foundation/*"
                      element="Nền tảng · Phòng học FL Studio"
                    />
                    <Route
                      path="/learn/song"
                      element="Dự án · Làm bài nhạc đầu tiên"
                    />
                    <Route
                      path="/learn/start"
                      element="Khởi đầu · Buổi học đầu tiên"
                    />
                    <Route
                      path="/learn/check"
                      element="Đánh giá · Khảo sát kiến thức"
                    />
                    <Route path="/profile" element="Hồ sơ · Cài đặt phòng học" />
                    <Route path="/progress/*" element="Tiến độ & Nhật ký luyện tập" />
                    <Route path="/progress" element="Dự án & Nhật ký luyện tập" />
                    <Route
                      path="/practice/clap"
                      element={<>Nhịp cơ bản · Bước {data.draft.step + 1}/5</>}
                    />
                    <Route
                      path="/practice/triad"
                      element="Piano Roll · Hòa âm"
                    />
                    <Route
                      path="/practice/bass"
                      element="Piano Roll · Bassline"
                    />
                    <Route
                      path="/studio"
                      element="Studio Hub · DAW"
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
                      element="Mix Studio · AI MixCoach"
                    />
                    <Route
                      path="/studio/compare"
                      element="Đối chiếu A/B và ABX"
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
                    350 bài tự học
                  </small>
                ) : isCompare ? (
                  <small className="topProgressPill">
                    Cân âm lượng tự động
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
            !localExercise && (
              <span className="studioTelemetryBar" aria-hidden="true">
                <i className="teleDot" />
                <strong>{activeBpm.toFixed(1)} BPM</strong>
                <span className="teleSep">·</span>
                <span>{isPracticeClap ? "4/4" : "C Maj"}</span>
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
            ) : isSelfCatalog ? (
              <>
                <span className="shortcutItem">
                  <kbd>/</kbd> Tìm bài
                </span>
                <span className="shortcutItem">
                  <kbd>↑↓</kbd> Đổi chương
                </span>
                <span className="shortcutItem">
                  <kbd>Enter</kbd> Mở bài
                </span>
                <span className="shortcutItem">
                  <kbd>Esc</kbd> Đóng ngăn xem nhanh
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : isPracticeClap ? (
              <>
                <span className="shortcutItem">
                  <kbd>Space</kbd> Phát bản của tôi
                </span>
                <span className="shortcutItem">
                  <kbd>M</kbd> Nghe mẫu
                </span>
                <span className="shortcutItem">
                  <kbd>←</kbd>
                  <kbd>→</kbd> Dịch Clap 2
                </span>
                <span className="shortcutItem">
                  <kbd>E</kbd> Tự kiểm bằng tai
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+Z</kbd>
                  <span className="shortcutPseudo" data-label="Hoàn tác" />
                </span>
              </>
            ) : isPractice ? (
              practiceTab === "drum" ? (
                <>
                  <span className="shortcutItem">
                    <kbd>Space</kbd> Phát nhịp
                  </span>
                  <span className="shortcutItem">
                    <kbd>A–N</kbd> 12-Pad Trống
                  </span>
                  <span className="shortcutItem">
                    <kbd>D</kbd> Gõ Clap
                  </span>
                  <span className="shortcutItem">
                    <kbd>T</kbd> Tap Tempo
                  </span>
                  <span className="shortcutItem">
                    <kbd>Ctrl+K</kbd> Tìm nhanh
                  </span>
                </>
              ) : practiceTab === "ear" ? (
                <>
                  <span className="shortcutItem">
                    <kbd>Space</kbd> Nghe câu hỏi
                  </span>
                  <span className="shortcutItem">
                    <kbd>R</kbd> Nghe từng nốt
                  </span>
                  <span className="shortcutItem">
                    <kbd>G</kbd> Nốt gốc C4
                  </span>
                  <span className="shortcutItem">
                    <kbd>1–8</kbd> Chọn đáp án
                  </span>
                  <span className="shortcutItem">
                    <kbd>Ctrl+K</kbd> Tìm nhanh
                  </span>
                </>
              ) : practiceTab === "chord" ? (
                <>
                  <span className="shortcutItem">
                    <kbd>Space</kbd> Nghe mẫu
                  </span>
                  <span className="shortcutItem">
                    <kbd>Enter</kbd> Kiểm tra
                  </span>
                  <span className="shortcutItem">
                    <kbd>Ctrl+K</kbd> Tìm nhanh
                  </span>
                </>
              ) : practiceTab === "bass" ? (
                <>
                  <span className="shortcutItem">
                    <kbd>Space</kbd> Nghe cùng Kick
                  </span>
                  <span className="shortcutItem">
                    <kbd>S</kbd> Solo 808
                  </span>
                  <span className="shortcutItem">
                    <kbd>Enter</kbd> Kiểm tra Sub
                  </span>
                  <span className="shortcutItem">
                    <kbd>Ctrl+K</kbd> Tìm nhanh
                  </span>
                </>
              ) : (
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
                    <kbd>A</kbd>
                    <kbd>B</kbd> Chọn đáp án
                  </span>
                  <span className="shortcutItem">
                    <kbd>Ctrl+K</kbd> Tìm nhanh
                  </span>
                </>
              )
            ) : isCalendar ? (
              <>
                <span className="shortcutItem">
                  <kbd>←</kbd>
                  <kbd>→</kbd> Đổi ngày
                </span>
                <span className="shortcutItem">
                  <kbd>T</kbd> Về hôm nay
                </span>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd> Kế hoạch / Chỉ tiêu
                </span>
                <span className="shortcutItem">
                  <kbd>8</kbd> Tổng kết 8 tuần
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : isProgress ? (
              <>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd> Chuyển Nhật ký
                </span>
                <span className="shortcutItem">
                  <kbd>G</kbd> Ghi +15 phút
                </span>
                <span className="shortcutItem">
                  <kbd>C</kbd> Mở lịch tháng
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : isStudioWorkstation ? (
              <>
                <span className="shortcutItem">
                  <kbd>Space</kbd> Phát/Dừng
                </span>
                <span className="shortcutItem">
                  <kbd>1–4</kbd> Đổi Dock
                </span>
                <span className="shortcutItem">
                  <kbd>P</kbd>
                  <kbd>D</kbd>
                  <kbd>T</kbd> Vẽ · Xóa · Tắt clip
                </span>
                <span className="shortcutItem">
                  <kbd>M</kbd> Nghe mẫu A/B
                </span>
                <span className="shortcutItem">
                  <kbd>Click phải</kbd> Xóa clip nhanh
                </span>
              </>
            ) : isCompare ? (
              <>
                <span className="shortcutItem">
                  <kbd>Space</kbd> Phát/Dừng
                </span>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd>
                  <kbd>3</kbd> Nghe A / B / X
                </span>
                <span className="shortcutItem">
                  <kbd>Tab</kbd> Đổi nhanh A ↔ B
                </span>
                <span className="shortcutItem">
                  <kbd>L</kbd> Cân âm lượng
                </span>
                <span className="shortcutItem">
                  <kbd>H</kbd> Lịch sử &amp; CSV
                </span>
              </>
            ) : pathname === "/studio/analyze" ? (
              <>
                <span className="shortcutItem">
                  <kbd>Space</kbd> Phát/Dừng
                </span>
                <span className="shortcutItem">
                  <kbd>A</kbd>
                  <kbd>B</kbd> Bản của tôi / Tham chiếu
                </span>
                <span className="shortcutItem">
                  <kbd>M</kbd> Mono Check
                </span>
                <span className="shortcutItem">
                  <kbd>1</kbd>
                  <kbd>2</kbd> Coach / Lịch sử
                </span>
                <span className="shortcutItem">
                  <kbd>Enter</kbd> Gửi Coach
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+K</kbd> Tìm nhanh
                </span>
              </>
            ) : pathname === "/practice/triad" || pathname === "/practice/bass" ? (
              <>
                <span className="shortcutItem">
                  <kbd>↑↓←→</kbd> Dịch nốt
                </span>
                <span className="shortcutItem">
                  <kbd>Del</kbd> Xóa nốt
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+Z</kbd>
                  <span className="shortcutPseudo" data-label="Hoàn tác" />
                </span>
                <span className="shortcutItem">
                  <kbd>Ctrl+D</kbd> Nhân bản nốt
                </span>
                <span className="shortcutItem">
                  <kbd>Esc</kbd> Dừng / Bỏ chọn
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
  goal = 30,
  title,
}: {
  minutes: number;
  goal?: number;
  title: string;
}) {
  const pct = Math.max(0, Math.min(1, minutes / Math.max(15, goal)));
  const r = 17.5;
  const circ = 2 * Math.PI * r;
  const offset = circ * (1 - pct);

  return (
    <Link
      className="timeToday"
      to="/progress/calendar"
      title={title}
      aria-label={`Hôm nay ${minutes} phút · Mở lịch học`}
    >
      <span className="railTimeCircle" style={{ position: "relative" }}>
        <svg
          viewBox="0 0 38 38"
          aria-hidden="true"
          style={{
            position: "absolute",
            inset: -1.5,
            width: 38,
            height: 38,
            pointerEvents: "none",
          }}
        >
          <circle
            cx="19"
            cy="19"
            r={r}
            fill="none"
            stroke="#E5C17A"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeDasharray={circ}
            strokeDashoffset={offset}
            transform="rotate(-90 19 19)"
            style={{
              transition: "stroke-dashoffset 260ms cubic-bezier(0.22, 1, 0.36, 1)",
            }}
          />
        </svg>
        {minutes}P
      </span>
      <small>Hôm nay</small>
    </Link>
  );
}
