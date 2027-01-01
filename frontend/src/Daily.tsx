import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { claimPlayback, observePlayback } from "./playbackFocus";
import { MixCoach } from "./MixCoach";
import {
  PracticeModeBar,
  type PracticeTabId,
} from "./PracticeModeBar";
import {
  PracticeMentorDock,
  type MentorSnapshot,
  type PracticeQuestItem,
} from "./PracticeMentorDock";
import { PracticeAbxTab } from "./PracticeAbxTab";
import { PracticeDrumTab, type DrumTelemetry } from "./PracticeDrumTab";
import { PracticeEarTab, type EarTelemetry } from "./PracticeEarTab";
import { PracticeChordTab, type ChordTelemetry } from "./PracticeChordTab";
import { PracticeBassTab, type BassTelemetry } from "./PracticeBassTab";
import { useLocation, useNavigationType, useSearchParams } from "react-router-dom";
import { MIN_PLAY_MS, sources } from "./playback";
import { Deck } from "./deck";
import type { Library, DailyTrial as Trial } from "./models";
import { request } from "./http";
import "./styles/practice-calm.css";

const WAVE_BARS = 140;

function wave(clip: AudioBuffer, scale: number) {
  const d = clip.getChannelData(0);
  return Array.from({ length: WAVE_BARS }, (_, i) => {
    const startIdx = Math.floor((i * d.length) / WAVE_BARS);
    const endIdx = Math.max(
      startIdx + 1,
      Math.floor(((i + 1) * d.length) / WAVE_BARS),
    );
    let maxAbs = 0;
    for (let j = startIdx; j < endIdx; j++) {
      const v = Math.abs(d[j]);
      if (v > maxAbs) maxAbs = v;
    }
    const peak = Math.max(1.2, Math.min(24, maxAbs * scale));
    const x = (i * 480) / WAVE_BARS + 1.5;
    return `M${x.toFixed(1)} ${(28 - peak).toFixed(1)}v${(2 * peak).toFixed(1)}`;
  }).join("");
}

function parseTab(raw: string | null): PracticeTabId {
  if (
    raw === "drum" ||
    raw === "ear" ||
    raw === "chord" ||
    raw === "bass" ||
    raw === "abx"
  ) {
    return raw;
  }
  return "abx";
}

export function Daily({ data }: { data: Library }) {
  const location = useLocation();
  const navigation = useNavigationType();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeTab = parseTab(searchParams.get("tab"));

  const advance = useRef(navigation === "PUSH" && location.state?.advance);
  const [asking, ask] = useState(false);
  const [attempt, retryLoad] = useState(0);
  const [id, next] = useState(
    () => sessionStorage.getItem("dailyEQ") || crypto.randomUUID(),
  );
  const [trial, set] = useState<Trial>(),
    [deck, ready] = useState<Deck>(),
    [error, say] = useState(""),
    [busy, wait] = useState(false);
  const [playing, mark] = useState(-1),
    [loop, repeat] = useState(true),
    [bounds, range] = useState([0, 4]),
    [speedVal, setSpeedVal] = useState(1),
    [volPct, setVolPct] = useState(64);
  const [recentHistory, setRecentHistory] = useState<
    { round: number; answer: string; outcome: "ok" | "miss" | "study" }[]
  >([]);

  // Live telemetry from tabs 2-5 for dynamic AI Mentor Dock & Context Pill
  const [drumTel, setDrumTel] = useState<DrumTelemetry>({
    bpm: 108,
    kitName: "Pop R&B",
    offsetMs: null,
    playing: false,
    onTargetHits: 0,
  });
  const [earTel, setEarTel] = useState<EarTelemetry>({
    mode: "Quãng",
    questionNum: 1,
    totalQuestions: 8,
    correct: 0,
    answered: 0,
  });
  const [chordTel, setChordTel] = useState<ChordTelemetry>({
    chordName: "Cmaj7",
    formula: "1-3-5-7",
    inversionLabel: "Thế gốc",
    matched: true,
    passedCount: 0,
  });
  const [bassTel, setBassTel] = useState<BassTelemetry>({
    tune: -2,
    decayMs: 740,
    sidechainPct: 25,
    satPct: 30,
    passed: false,
  });

  const drumToggleRef = useRef<(() => void) | null>(null);
  const earRootRef = useRef<(() => void) | null>(null);
  const chordPlayRef = useRef<(() => void) | null>(null);
  const bassSoloRef = useRef<(() => void) | null>(null);

  const retries = useRef(new Map<number, () => void>());
  const seek = useRef<HTMLInputElement>(null),
    clock = useRef<HTMLOutputElement>(null),
    line = useRef<HTMLDivElement>(null),
    [waves, show] = useState<string[]>([]);

  // Notify StudioShell Bottom Shortcut Strip whenever activeTab changes
  useEffect(() => {
    window.dispatchEvent(
      new CustomEvent("daw-practice-tab", { detail: { tab: activeTab } }),
    );
  }, [activeTab]);

  const selectTab = useCallback(
    (tab: PracticeTabId) => {
      if (deck) {
        deck.stop();
        deck.silence();
        mark(-1);
      }
      const nextParams = new URLSearchParams(searchParams);
      if (tab === "abx") nextParams.delete("tab");
      else nextParams.set("tab", tab);
      setSearchParams(nextParams, { replace: true });
    },
    [deck, searchParams, setSearchParams],
  );

  useEffect(() => {
    const d = new Deck((i) => {
      if (!alive) return;
      const source = sources[i];
      const send = () =>
        request<Trial>("daily/" + id + "/played", "POST", {
          source,
          milliseconds: MIN_PLAY_MS,
        })
          .then((t) => {
            if (!alive) return;
            set((old) =>
              old?.answer
                ? old
                : old
                  ? { ...old, heard: [...new Set([...old.heard, ...t.heard])] }
                  : t,
            );
            retries.current.delete(i);
            if (!retries.current.size) say("");
          })
          .catch(() => {
            if (alive) {
              retries.current.set(i, send);
              say("Chưa lưu được lượt phát.");
            }
          });
      void send();
    });
    d.error = (text) => {
      if (alive) {
        say(text);
        window.dispatchEvent(new Event("deckstop"));
      }
    };
    retries.current.clear();
    let alive = true;
    sessionStorage.setItem("dailyEQ", id);
    request<Trial>("daily/" + id, "POST")
      .then(async (t) => {
        if (!alive) return;
        if (advance.current && t.answer) {
          advance.current = false;
          newRound();
          return;
        }
        advance.current = false;
        await d.load(id);
        if (alive) {
          set(t);
          const pair = d.clips.slice(0, 2);
          const peak = Math.max(
            ...pair.map((clip) =>
              clip
                .getChannelData(0)
                .reduce((v, x) => Math.max(v, Math.abs(x)), 0),
            ),
          );
          show(pair.map((clip) => wave(clip, 22 / (peak || 1))));
          ready(d);
        }
      })
      .catch(() => {
        if (alive) say("Không mở được mẫu. Hãy tải lại trang.");
      });

    function stop() {
      d.stop();
      d.silence();
      mark(-1);
      window.dispatchEvent(new Event("deckstop"));
    }

    let timer = 0;
    let sequence = 0;
    function sync() {
      const current = ++sequence;
      void request<Trial>("daily/" + id, "POST")
        .then((t) => {
          if (alive && current === sequence)
            set((previous) => (previous?.answer && !t.answer ? previous : t));
        })
        .catch(() => {
          if (alive) say("Chưa cập nhật được tiến độ. Hãy kiểm tra kết nối.");
        });
    }
    function midnight() {
      const day = 86400000;
      timer = window.setTimeout(
        () => {
          sync();
          midnight();
        },
        day - ((Date.now() + 7 * 3600000) % day) + 1000,
      );
    }
    midnight();

    const release = observePlayback(d, stop);
    window.addEventListener("focus", sync);
    window.addEventListener("blur", stop);
    window.addEventListener("pagehide", stop);
    return () => {
      release();
      d.close();
      alive = false;
      window.clearTimeout(timer);
      window.removeEventListener("focus", sync);
      window.removeEventListener("pagehide", stop);
      window.removeEventListener("blur", stop);
    };
  }, [id, attempt]);

  // Tab 1 (ABX) keyboard shortcuts: 1/2/3, Space, L, A/B, Esc
  useEffect(() => {
    if (activeTab !== "abx" || !deck) return;
    function onShortcut(e: KeyboardEvent) {
      if (e.key === "Escape") {
        deck!.stop();
        deck!.silence();
        mark(-1);
        paint(deck!.offset);
        return;
      }
      if (document.querySelector("dialog[open]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      const el = e.target as HTMLElement | null;
      if (
        el &&
        el.matches("input,textarea,select,button,a,[contenteditable]")
      ) {
        return;
      }
      if (e.key === "1") {
        e.preventDefault();
        document.querySelector<HTMLButtonElement>(".proSourceBtn.srcA")?.click();
      } else if (e.key === "2") {
        e.preventDefault();
        document.querySelector<HTMLButtonElement>(".proSourceBtn.srcB")?.click();
      } else if (e.key === "3") {
        e.preventDefault();
        document.querySelector<HTMLButtonElement>(".proSourceBtn.srcX")?.click();
      } else if (e.code === "Space") {
        e.preventDefault();
        document
          .querySelector<HTMLButtonElement>(".calmAbxTransport button.cta")
          ?.click();
      } else if (e.key.toLowerCase() === "l") {
        e.preventDefault();
        document
          .querySelector<HTMLButtonElement>('[aria-label="Lặp đoạn"]')
          ?.click();
      } else if (e.key.toLowerCase() === "a") {
        e.preventDefault();
        document.querySelector<HTMLButtonElement>(".calmChoiceBtn.choiceA")?.click();
      } else if (e.key.toLowerCase() === "b") {
        e.preventDefault();
        document.querySelector<HTMLButtonElement>(".calmChoiceBtn.choiceB")?.click();
      }
    }
    window.addEventListener("keydown", onShortcut);
    return () => window.removeEventListener("keydown", onShortcut);
  }, [activeTab, deck]);

  function newRound() {
    ask(false);
    say("");
    ready(undefined);
    set(undefined);
    repeat(true);
    range([0, 4]);
    setSpeedVal(1);
    mark(-1);
    next(crypto.randomUUID());
  }

  function paint(t: number) {
    if (seek.current) {
      seek.current.value = String(t);
      seek.current.style.setProperty("--played", t * 25 + "%");
    }
    if (clock.current) clock.current.value = t.toFixed(2) + " / 4.00 s";
    if (line.current) line.current.style.left = t * 25 + "%";
  }

  useEffect(() => {
    if (!deck || playing < 0) return;
    let frame = 0;
    function tick() {
      deck!.measure();
      paint(deck!.position());
      frame = requestAnimationFrame(tick);
    }
    tick();
    return () => cancelAnimationFrame(frame);
  }, [deck, playing]);

  const pause = useCallback(() => {
    if (!deck) return;
    deck.stop();
    mark(-1);
    paint(deck.offset);
  }, [deck]);

  const play = useCallback(
    (i: number) => {
      if (!deck) return;
      if (!retries.current.size) say("");
      window.dispatchEvent(new Event("deckstop"));
      claimPlayback(deck);
      try {
        deck.play(
          i,
          () => {
            mark(-1);
            paint(deck.offset);
          },
          () => {
            mark(-1);
            say("Trình duyệt chặn âm thanh. Bấm phát để thử lại.");
          },
        );
        mark(i);
      } catch {
        pause();
        say("Chưa mở được thiết bị âm thanh. Kiểm tra đầu ra rồi thử lại.");
      }
    },
    [deck, pause],
  );

  const topicLabel = useMemo(() => {
    if (activeTab === "drum")
      return `12-Pad · 16 bước · ${drumTel.kitName}`;
    if (activeTab === "ear")
      return `Luyện tai · ${earTel.mode} cơ bản`;
    if (activeTab === "chord")
      return `Hợp âm · ${chordTel.chordName} · 2 Quãng tám`;
    if (activeTab === "bass")
      return `Bass 808 · C2 (${(65.41 * Math.pow(2, bassTel.tune / 12)).toFixed(1)} Hz)`;
    return "EQ · 2.5 kHz · Cân RMS";
  }, [activeTab, drumTel, earTel, chordTel, bassTel]);

  if (!deck || !trial) {
    return (
      <div className="calmPracticeLoading">
        <p role="status">
          {error || "Đang chuẩn bị phòng tập…"}
          {error && (
            <button
              type="button"
              onClick={() => {
                say("");
                retryLoad((x) => x + 1);
              }}
            >
              Thử lại
            </button>
          )}
        </p>
      </div>
    );
  }

  function move(t: number) {
    pause();
    deck!.offset = t;
    paint(t);
    if (playing >= 0) play(playing);
  }

  function applySpeed(nextSpeed: number) {
    const wasPlaying = playing;
    pause();
    deck!.speed = nextSpeed;
    setSpeedVal(nextSpeed);
    if (wasPlaying >= 0) play(wasPlaying);
  }

  async function answer(guess: string) {
    if (busy || (guess !== "study" && trial?.heard.length !== 3)) return;
    wait(true);
    say("");
    pause();
    try {
      const updated = await request<Trial>("daily/" + id, "POST", { guess });
      set(updated);
      if (updated.answer) {
        setRecentHistory((prev) =>
          [
            {
              round: prev.length + 1,
              answer: updated.answer || "",
              outcome: (guess === "study"
                ? "study"
                : guess === updated.answer
                  ? "ok"
                  : "miss") as "ok" | "miss" | "study",
            },
            ...prev,
          ].slice(0, 5),
        );
      }
    } catch (err) {
      if (err instanceof Error && err.message === "conflict") {
        say("Lượt này đã được trả lời ở tab khác. Đang đọc kết quả.");
        try {
          set(await request<Trial>("daily/" + id, "POST"));
          say("Đã mở kết quả lưu ở tab khác.");
        } catch {
          say("Tải lại để mở kết quả ở tab khác.");
        }
      } else say("Chưa lưu được. Chọn lại để thử hoặc tải lại để kiểm tra.");
    } finally {
      wait(false);
    }
  }

  const done = !!trial.answer;
  const study = trial.guess === "study";
  const correct = trial.guess === trial.answer;
  const clapDone = trial.clap || drumTel.onTargetHits > 0;
  const missing = sources.filter((n) => !trial.heard.includes(n));

  // Combined live session accuracy (ABX + Ear Training)
  const totalCorrect = trial.correct + earTel.correct;
  const totalAnswered = trial.total + earTel.answered;
  const accuracyPct = totalAnswered
    ? Math.round((totalCorrect / totalAnswered) * 100)
    : 0;

  // Dynamic AI Mentor Snapshot per active tab
  const mentor: MentorSnapshot =
    activeTab === "drum"
      ? {
          badge: "Cân phách Clap · ±10 ms",
          actionLabel: drumTel.playing ? "Dừng nhịp" : "Phát nhịp",
          onAction: () => drumToggleRef.current?.(),
          advice:
            "Bật lưới nhịp và gõ phím D (Clap) vào phách 2 và 4 để giữ độ lệch trong vùng xanh ±10 ms.",
          stats: [
            ["TEMPO", `${drumTel.bpm} BPM`],
            ["MỤC TIÊU", "±10 ms"],
            [
              "ĐỘ LỆCH",
              drumTel.offsetMs === null
                ? "0 ms"
                : `${drumTel.offsetMs > 0 ? "+" : ""}${drumTel.offsetMs} ms`,
            ],
          ],
        }
      : activeTab === "ear"
        ? {
            badge: "Luyện quãng · C4 gốc",
            actionLabel: "Nghe gốc C4",
            onAction: () => earRootRef.current?.(),
            advice:
              "So sánh khoảng cách từ nốt gốc C4 lên nốt đích; nghe lại từng nốt (phím R) nếu chưa chắc.",
            stats: [
              ["CHẾ ĐỘ", earTel.mode],
              ["NỐT GỐC", "C4 (261Hz)"],
              ["CÂU HỎI", `${earTel.questionNum} / ${earTel.totalQuestions}`],
            ],
          }
        : activeTab === "chord"
          ? {
              badge: `Hòa thanh · ${chordTel.chordName}`,
              actionLabel: "Nghe mẫu",
              onAction: () => chordPlayRef.current?.(),
              advice:
                "Xếp 4 nốt trên bàn phím; thử chuyển sang Đảo 1 và Đảo 2 để nghe màu dẫn bè mượt hơn.",
              stats: [
                ["HỢP ÂM", chordTel.chordName],
                ["CÔNG THỨC", chordTel.formula],
                ["THẾ BẤM", chordTel.inversionLabel],
              ],
            }
          : activeTab === "bass"
            ? {
                badge: "Cân Sub & Kick",
                actionLabel: "Solo 808",
                onAction: () => bassSoloRef.current?.(),
                advice:
                  "Chỉnh Tune về 0 st (C2), rút Decay gọn trong 380–520 ms trước Phách 3 và tăng Sidechain để Kick không bị đục.",
                stats: [
                  [
                    "CAO ĐỘ",
                    `${bassTel.tune > 0 ? "+" : ""}${bassTel.tune} st`,
                  ],
                  ["DECAY", `${bassTel.decayMs} ms`],
                  ["SIDECHAIN", `${bassTel.sidechainPct}%`],
                ],
              }
            : {
                badge: "Gợi ý nghe · 2.5 kHz",
                actionLabel: "Nghe lại X",
                onAction: () => {
                  pause();
                  deck.offset = deck.left;
                  play(2);
                },
                advice: done
                  ? (study
                      ? "Tự học. "
                      : correct
                        ? "Đúng trên mẫu này. "
                        : "Thử so lại. ") +
                    "B cắt 6 dB ở 2.5 kHz (Q 1) trước cân mức. So X với " +
                    trial.answer +
                    "."
                  : "Tập trung dải 2.5 kHz ở tiếng vỗ tay giây 0.5; so độ sáng (presence) của A và B với X.",
                stats: [
                  ["DẢI NGHE", "2.5 kHz"],
                  ["CÂN MỨC", "0.0 dB"],
                  ["TIẾN ĐỘ", `${trial.heard.length}/3 nguồn`],
                ],
              };

  const quests: PracticeQuestItem[] = [
    {
      id: "abx",
      label: "Luyện ABX · EQ",
      progress: `${Math.min(3, trial.today)}/3 · +50 XP`,
      done: trial.today >= 3,
      onClick: () => selectTab("abx"),
    },
    {
      id: "clap",
      label: "Cân phách Clap ±10ms",
      progress: `${clapDone ? 1 : 0}/1 · +30 XP`,
      done: clapDone,
      onClick: () => selectTab("drum"),
    },
    {
      id: "chord-808",
      label: "Dựng hợp âm / Cân 808",
      progress: `${chordTel.passedCount > 0 || bassTel.passed ? 1 : 0}/1 · +25 XP`,
      done: chordTel.passedCount > 0 || bassTel.passed,
      onClick: () => selectTab(chordTel.passedCount > 0 ? "bass" : "chord"),
    },
  ];

  return (
    <div className="calmPracticeRoot">
      <PracticeModeBar
        activeTab={activeTab}
        onSelectTab={selectTab}
        topicLabel={topicLabel}
      />

      <div className="daily calmPracticeSplit">
        <div className="calmPracticeStage">
          {activeTab === "abx" && (
            <PracticeAbxTab
              deck={deck}
              trial={trial}
              waves={waves}
              playing={playing}
              loop={loop}
              bounds={bounds}
              speedVal={speedVal}
              volPct={volPct}
              done={done}
              study={study}
              correct={correct}
              busy={busy}
              missing={missing}
              error={error}
              hasRetries={retries.current.size > 0}
              seekRef={seek}
              clockRef={clock}
              lineRef={line}
              onPlay={play}
              onPause={pause}
              onMove={move}
              onToggleLoop={() => {
                paint(deck.setLoop(!loop));
                repeat(!loop);
                if (playing >= 0) play(playing);
              }}
              onRangeChange={(idx, val) => {
                if (idx) deck.right = val;
                else deck.left = val;
                range([deck.left, deck.right]);
                move(deck.left);
              }}
              onSpeedChange={applySpeed}
              onVolumeChange={(v) => {
                setVolPct(v);
                deck.volume(v / 100);
              }}
              onAnswer={(g) => void answer(g)}
              onNewRound={newRound}
              onRetry={() => retries.current.forEach((fn) => fn())}
            />
          )}

          {activeTab === "drum" && (
            <PracticeDrumTab
              deck={deck}
              pauseAbx={pause}
              onTelemetry={setDrumTel}
              togglePlayRef={drumToggleRef}
            />
          )}

          {activeTab === "ear" && (
            <PracticeEarTab
              onTelemetry={setEarTel}
              playRootRef={earRootRef}
            />
          )}

          {activeTab === "chord" && (
            <PracticeChordTab
              onTelemetry={setChordTel}
              playSampleRef={chordPlayRef}
            />
          )}

          {activeTab === "bass" && (
            <PracticeBassTab
              onTelemetry={setBassTel}
              soloRef={bassSoloRef}
            />
          )}
        </div>

        <PracticeMentorDock
          activeTab={activeTab}
          mentor={mentor}
          asking={asking}
          onToggleAsk={() => {
            ask(!asking);
            if (!asking) {
              requestAnimationFrame(() =>
                document
                  .querySelector<HTMLTextAreaElement>(
                    ".calmEarCoachDrawer textarea",
                  )
                  ?.focus(),
              );
            }
          }}
          accuracyPct={accuracyPct}
          correctCount={totalCorrect}
          totalCount={totalAnswered}
          achievementsCount={data.rewards.achievements.length}
          recentHistory={recentHistory}
          quests={quests}
        />
      </div>

      {/* Inline AI Mentor Question Slide-over Drawer (preserves mix-coach.spec.ts!) */}
      {asking && (
        <div
          className="calmEarCoachBackdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) ask(false);
          }}
        >
          <aside className="calmEarCoachDrawer">
            <div className="calmEarDrawerHead">
              <strong>Hỏi AI Mentor về bài tập</strong>
              <button
                type="button"
                className="calmSubtleBtn"
                onClick={() => {
                  ask(false);
                  document
                    .querySelector<HTMLButtonElement>(".askEar")
                    ?.focus();
                }}
              >
                Về bài nghe
              </button>
            </div>
            {done && (
              <p className="calmEarContextSummary">
                {study
                  ? "Lượt tự học"
                  : correct
                    ? "Bạn chọn đúng mẫu này"
                    : "Hãy thử lại"}{" "}
                · X giống {trial.answer}. So lại độ sáng trước khi đổi mẫu.
              </p>
            )}
            <MixCoach ear key={id} />
          </aside>
        </div>
      )}
    </div>
  );
}
