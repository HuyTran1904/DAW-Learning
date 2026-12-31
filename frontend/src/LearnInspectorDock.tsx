import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Check, Play, Square } from "lucide-react";
import type { Lesson } from "./models";
import {
  classifySkillDomain,
  DOMAIN_META,
  GENRE_FILTERS,
  matchingGenresForLesson,
  type GenreFilterId,
} from "./learnDomain";

const STEP_LABELS = [
  "1. Nghe phân biệt mẫu A/B",
  "2. Thực hành trên lưới / DAW",
  "3. Tự kiểm trên bản riêng",
] as const;

export function LearnInspectorDock({
  lesson,
  allLessons,
  tierIndex,
  code,
  dueLessons,
  codeMap,
  onSelectSkill,
  onOpenLesson,
  onSelectGenre,
}: {
  lesson?: Lesson;
  allLessons: Lesson[];
  tierIndex: number;
  code: string;
  dueLessons: Lesson[];
  codeMap: Map<string, string>;
  onSelectSkill: (id: string) => void;
  onOpenLesson: (id: string) => void;
  onSelectGenre: (genre: GenreFilterId) => void;
}) {
  const [playingId, setPlayingId] = useState<string>("");
  const audioCtxRef = useRef<AudioContext | null>(null);
  const stopFnRef = useRef<(() => void) | null>(null);

  function stopPreview() {
    if (stopFnRef.current) {
      stopFnRef.current();
      stopFnRef.current = null;
    }
    setPlayingId("");
  }

  useEffect(() => {
    stopPreview();
  }, [lesson?.id]);

  useEffect(() => {
    return () => {
      stopPreview();
      if (audioCtxRef.current && audioCtxRef.current.state !== "closed") {
        void audioCtxRef.current.close().catch(() => {});
      }
    };
  }, []);

  async function togglePreview() {
    if (!lesson) return;
    if (playingId === lesson.id) {
      stopPreview();
      return;
    }
    stopPreview();

    const AudioCtor =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext })
        .webkitAudioContext;
    if (!AudioCtor) return;

    if (!audioCtxRef.current || audioCtxRef.current.state === "closed") {
      audioCtxRef.current = new AudioCtor();
    }
    const ctx = audioCtxRef.current;
    if (ctx.state === "suspended") {
      await ctx.resume().catch(() => {});
    }

    const activeLessonId = lesson.id;
    let cancelled = false;
    setPlayingId(activeLessonId);

    try {
      const resp = await fetch(`/api/v1/lessons/${activeLessonId}/audio`);
      if (!resp.ok) throw new Error("audio-fetch-failed");
      const buf = await resp.arrayBuffer();
      if (cancelled) return;
      const decoded = await ctx.decodeAudioData(buf);
      if (cancelled) return;

      const src = ctx.createBufferSource();
      const gain = ctx.createGain();
      src.buffer = decoded;
      gain.gain.setValueAtTime(0.85, ctx.currentTime);
      src.connect(gain);
      gain.connect(ctx.destination);
      src.onended = () => {
        if (!cancelled) setPlayingId("");
      };
      src.start(0);
      stopFnRef.current = () => {
        cancelled = true;
        try {
          src.stop();
          src.disconnect();
          gain.disconnect();
        } catch {
          /* already stopped */
        }
      };
    } catch {
      if (cancelled) return;
      // Clean local Web Audio synth fallback if audio endpoint unavailable
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      const domain = classifySkillDomain(lesson);
      const baseHz =
        domain === "rhythm"
          ? 110
          : domain === "harmony"
            ? 261.63
            : domain === "mix"
              ? 440
              : 329.63;
      osc.type = domain === "harmony" ? "triangle" : "sine";
      osc.frequency.setValueAtTime(baseHz, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(
        baseHz * 1.25,
        ctx.currentTime + 0.65,
      );
      gain.gain.setValueAtTime(0.001, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.16, ctx.currentTime + 0.04);
      gain.gain.exponentialRampToValueAtTime(0.0008, ctx.currentTime + 1.35);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.onended = () => {
        if (!cancelled) setPlayingId("");
      };
      osc.start();
      osc.stop(ctx.currentTime + 1.4);
      stopFnRef.current = () => {
        cancelled = true;
        try {
          osc.stop();
          osc.disconnect();
          gain.disconnect();
        } catch {
          /* already stopped */
        }
      };
    }
  }

  if (!lesson) {
    return (
      <aside
        className="learnInspectorDock"
        aria-label="Chi tiết kỹ năng đang chọn"
      >
        <div className="learnInspectorEmpty">
          Chọn một thẻ kỹ năng bên trái để xem lộ trình tín hiệu và mục tiêu bài
          học.
        </div>
      </aside>
    );
  }

  const domain = classifySkillDomain(lesson);
  const domainInfo = DOMAIN_META[domain];
  const isPlaying = playingId === lesson.id;
  const genres = matchingGenresForLesson(lesson);
  const statusText = lesson.due
    ? "Đến hạn ôn"
    : lesson.confirmed
      ? "Có minh chứng"
      : lesson.steps >= 3
        ? "Đủ 3/3 bước"
        : lesson.steps > 0
          ? "Đang học"
          : "Chưa học";

  return (
    <aside
      className="learnInspectorDock"
      data-domain={domain}
      aria-label="Chi tiết kỹ năng đang chọn"
    >
      <div className="learnInspectorScroll">
        <div key={lesson.id} className="learnInspectorAnimatedBody">
          <div className="inspectorTopMeta">
            <span className="inspectorDomainBadge" data-domain={domain}>
              ● TẦNG {tierIndex + 1} · {lesson.level.toUpperCase()} ·{" "}
              {domainInfo.shortLabel}
            </span>
          </div>

          <h2 className="inspectorSkillTitle">{lesson.title}</h2>

          <div className="inspectorSubStats studioMono">
            <span>#{code}</span>
            <span className="dotSep">·</span>
            <span>{lesson.minutes} phút</span>
            <span className="dotSep">·</span>
            <span
              className={
                "inspectorStatusLabel " +
                (lesson.due
                  ? "due"
                  : lesson.confirmed || lesson.steps >= 3
                    ? "done"
                    : "idle")
              }
            >
              {statusText}
            </span>
          </div>

          <div className="inspectorPreviewBox">
            <button
              type="button"
              className={
                "inspectorAudioBtn" + (isPlaying ? " isPlaying" : "")
              }
              aria-pressed={isPlaying}
              onClick={() => void togglePreview()}
            >
              {isPlaying ? (
                <>
                  <Square className="audioStopIcon" aria-hidden="true" />
                  <span>Đang phát mẫu</span>
                  <span className="inspectorMiniEq" aria-hidden="true">
                    <i />
                    <i />
                    <i />
                    <i />
                  </span>
                </>
              ) : (
                <>
                  <Play className="audioPlayIcon" aria-hidden="true" />
                  <span>Nghe thử minh họa</span>
                </>
              )}
            </button>
          </div>

          <div className="inspectorBlock">
            <span className="inspectorSectionLabel">TIÊN QUYẾT</span>
            {lesson.prerequisites.length > 0 ? (
              <div className="inspectorPrereqList">
                {lesson.prerequisites.map((pid) => {
                  const pre = allLessons.find((x) => x.id === pid);
                  const preCode = codeMap.get(pid);
                  return (
                    <button
                      key={pid}
                      type="button"
                      className="learnPrereqChip"
                      onClick={() => onSelectSkill(pid)}
                      title={`Nhảy tới kỹ năng tiên quyết: ${pre?.title || pid}`}
                    >
                      {preCode && (
                        <small className="studioMono">#{preCode}</small>
                      )}
                      <span>{pre?.title || pid}</span>
                    </button>
                  );
                })}
              </div>
            ) : (
              <small className="inspectorPrereqEmpty">
                Kỹ năng nền tảng · Không yêu cầu bài trước
              </small>
            )}
          </div>

          <div className="inspectorBlock">
            <span className="inspectorSectionLabel">MỤC TIÊU</span>
            <p className="inspectorObjective">{lesson.objective}</p>
          </div>

          <div className="inspectorBlock">
            <div className="inspectorProgressHead">
              <span className="inspectorSectionLabel">TIẾN ĐỘ BÀI HỌC</span>
              <strong className="inspectorProgressCount studioMono">
                {lesson.steps}/3 bước
              </strong>
            </div>

            <div className="inspectorSmoothBars" aria-hidden="true">
              {[0, 1, 2].map((idx) => (
                <span key={idx} className="smoothBarTrack">
                  <i
                    className="smoothBarFill"
                    style={{ width: lesson.steps > idx ? "100%" : "0%" }}
                  />
                </span>
              ))}
            </div>

            <ul className="inspectorChecklist">
              {STEP_LABELS.map((label, idx) => {
                const done = lesson.steps > idx;
                return (
                  <li
                    key={label}
                    className={"inspectorCheckItem" + (done ? " isDone" : "")}
                  >
                    <span>{label}</span>
                    <span className="checkBoxVisual" aria-hidden="true">
                      {done && <Check />}
                    </span>
                  </li>
                );
              })}
            </ul>
          </div>

          <div className="inspectorBlock">
            <span className="inspectorSectionLabel">ÁP DỤNG CHO DÒNG NHẠC</span>
            <div className="inspectorGenreTags">
              {genres.map((gLabel) => {
                const match = GENRE_FILTERS.find((g) => g.label === gLabel);
                return (
                  <button
                    key={gLabel}
                    type="button"
                    className="inspectorGenreChip"
                    onClick={() => match && onSelectGenre(match.id)}
                  >
                    {gLabel}
                  </button>
                );
              })}
            </div>
          </div>

          <Link
            to={"/learn/" + lesson.id}
            className="learnChampagneBtn inspectorPrimaryCta"
          >
            <span className="btnSheen" aria-hidden="true" />
            <span>Mở bài học</span>
            <span className="btnArrow" aria-hidden="true">
              →
            </span>
          </Link>
        </div>

        <div className="inspectorDueSection">
          <div className="inspectorProgressHead">
            <span className="inspectorSectionLabel dueHeading">
              CẦN ÔN HÔM NAY
            </span>
            <small className="studioMono">{dueLessons.length} kỹ năng</small>
          </div>

          {dueLessons.length > 0 ? (
            <div className="inspectorDueList">
              {dueLessons.slice(0, 5).map((dueItem) => {
                const dCode = codeMap.get(dueItem.id) || "01";
                const isCurrent = dueItem.id === lesson.id;
                return (
                  <button
                    key={dueItem.id}
                    type="button"
                    className={
                      "inspectorDueRow" + (isCurrent ? " isSelected" : "")
                    }
                    onClick={() => onSelectSkill(dueItem.id)}
                    onDoubleClick={() => onOpenLesson(dueItem.id)}
                    title="Nhấp để xem nhánh · Nhấp đúp để mở bài học"
                  >
                    <span className="dueRowLeft">
                      <b className="studioMono">{dCode}</b>
                      <span>{dueItem.title}</span>
                    </span>
                    <span className="dueRowSteps studioMono">
                      {dueItem.steps}/3
                    </span>
                  </button>
                );
              })}
            </div>
          ) : (
            <small className="inspectorDueEmpty">
              Chưa có kỹ năng nào đến hạn ôn hôm nay.
            </small>
          )}
        </div>
      </div>
    </aside>
  );
}
