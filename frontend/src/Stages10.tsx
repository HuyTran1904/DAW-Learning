import { useState, type CSSProperties } from "react";
import { Link } from "react-router-dom";
import { claimPlayback } from "./playbackFocus";
import type { DeepLesson, StudyLog } from "./models";
import "./stages10.css";
import { ContrastLab } from "./ContrastLab10";
import { lessonDemos } from "./lessonDemo10";
import { guides, relatedGuide } from "./flGuides";

const stages = [
  "Tổng quan",
  "Nguyên lý",
  "Nghe thử",
  "Thực hành",
  "Nộp bài",
  "Đánh giá",
  "Ôn tập",
];
export function useStages(
  d: DeepLesson | undefined,
  e: StudyLog,
  review: boolean,
  active: boolean,
) {
  const [stage, choose] = useState(
    review ? 6 : e.state === "submitted" ? 4 : e.step || e.help ? 3 : 0,
  );
  const [all, expand] = useState(false);
  const [layout, display] = useState("Thường");
  const [size, scale] = useState(16);
  const [error, fail] = useState(false);
  const guided = !!d && active && !all;
  const enabled = [0, 1, ...(d?.media !== "none" ? [2] : []), 3, 4, 5, 6];
  const index = enabled.indexOf(stage);
  const move = (step: number) => {
    if (!guided || !enabled.includes(step)) return;
    claimPlayback(choose);
    choose(step);
    const target = document.getElementById("stages10");
    target?.focus({ preventScroll: true });
    target?.closest(".work10")?.scrollIntoView({ block: "start" });
  };
  const guide = d
    ? guides[relatedGuide(d.id, d.steps.map((s) => s.action).join(" "))]
    : undefined;
  const toolbar = d && active && (
    <div className="work10">
      <div className="stageTools">
        <button
          onClick={() => {
            claimPlayback(choose);
            expand(!all);
          }}
        >
          {all ? "Học từng phần" : "Sổ đầy đủ"}
        </button>
        <label>
          Bố cục{" "}
          <select value={layout} onChange={(ev) => display(ev.target.value)}>
            {["Thường", "Tập trung", "Thu gọn", "Cạnh FL Studio"].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Chữ{" "}
          <select value={size} onChange={(ev) => scale(+ev.target.value)}>
            {[16, 18, 20, 22].map((n) => (
              <option key={n}>{n}</option>
            ))}
          </select>
        </label>
        {guide && (
          <Link
            target="_blank"
            rel="noopener"
            to={"/studio/fl?topic=" + encodeURIComponent(guide[0])}
          >
            Sơ đồ · {guide[0]} ↗
          </Link>
        )}
        {document.fullscreenEnabled && (
          <button
            onClick={async () => {
              try {
                fail(false);
                if (document.fullscreenElement) await document.exitFullscreen();
                else await document.documentElement.requestFullscreen();
              } catch {
                fail(true);
              }
            }}
          >
            Bật / tắt toàn màn hình
          </button>
        )}
        {error && (
          <small>Trình duyệt chặn toàn màn hình. Thử chế độ Tập trung.</small>
        )}
      </div>
      {guided && (
        <nav
          aria-label="Các phần bài học"
          id="stages10"
          tabIndex={-1}
          onKeyDown={(ev) => {
            if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") {
              ev.preventDefault();
              move(enabled[index + (ev.key === "ArrowRight" ? 1 : -1)]);
            }
          }}
        >
          {enabled.map((n) => (
            <button
              key={n}
              aria-current={stage === n ? "step" : undefined}
              onClick={() => move(n)}
            >
              {stages[n]}
            </button>
          ))}
        </nav>
      )}
    </div>
  );
  const bottom = guided && (
    <>
      <button disabled={index === 0} onClick={() => move(enabled[index - 1])}>
        Phần trước
      </button>
      <button
        disabled={index === enabled.length - 1}
        onClick={() => move(enabled[index + 1])}
      >
        Phần sau
      </button>
    </>
  );
  const frame = {
    className: "lesson10",
    "data-stage": guided ? stage : "all",
    "data-layout": layout,
    style: { "--reading-size": size + "px" } as CSSProperties,
  };
  return { frame, toolbar, stage, guided, move, bottom };
}

export function ListenStage({
  objective,
  d,
}: {
  objective: string;
  d: DeepLesson;
}) {
  const demo = lessonDemos[d.id];
  return (
    <section className="listen10">
      <h2>Nghe trước khi chỉnh</h2>
      <p>{objective}</p>
      <p>{d.compare}</p>
      {demo ? (
        <>
          <p>{demo.check}</p>
          <Link
            className="action10"
            to={demo.href}
            target="_blank"
            rel="noopener"
          >
            {demo.title} ↗
          </Link>
          <p>
            Thử ở thẻ mới rồi quay lại đối chiếu bản của bạn. Ví dụ không tính
            là bài nộp.
          </p>
        </>
      ) : (
        <>
          <ContrastLab d={d} key={d.id} />
          <Link to="/studio/sound" target="_blank" rel="noopener">
            Mở phòng nghe ở thẻ khác
          </Link>
        </>
      )}
    </section>
  );
}
