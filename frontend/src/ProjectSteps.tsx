import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { request } from "./http";
import type { Notebook, PieceTake, PieceData, ReviewPlan } from "./models";
import { arrangePiece } from "./foundationScore";
import type { Playback } from "./audio";

const stages = [
  "Vòng trống",
  "Câu hai đến bốn ô",
  "Đệm bốn ô",
  "Bốn lớp trong tám ô",
  "Bản hai phần",
  "Đổi chất liệu",
];
const skills = {
  ear: "Nghe lệch",
  grid: "Tiết tấu",
  interval: "Quãng",
  scale: "Âm giai",
  chord: "Hợp âm",
  repair: "Sửa nốt",
};
type Props = {
  book: Notebook;
  take?: PieceTake;
  data: PieceData;
  dirty: boolean;
  show: (s: string) => void;
  patch: (v: Partial<PieceData>) => void;
  play: (p: Playback) => void;
};
export function ProjectSteps({
  data: d,
  book,
  take,
  patch,
  dirty,
  play,
  show,
}: Props) {
  const [plans, refresh] = useState<ReviewPlan[]>([]);
  const [error, warn] = useState(false);
  useEffect(() => {
    request<ReviewPlan[]>("foundation/reviews", "POST", book)
      .then(refresh)
      .catch(() => warn(true));
  }, [book]);
  const stage = d.milestone ?? 0;
  const m = take?.milestones[stage];

  function choose(n: number) {
    patch({
      milestone: n,
      reflection: "",
      self_listened: false,
      cursor: [0, 1, 0, 4, 8, 8][n],
    });
  }
  return (
    <>
      <div className="fd-row">
        <label>
          Sản phẩm
          <select
            disabled={dirty && !!d.reflection}
            value={stage}
            onChange={(e) => choose(+e.target.value)}
          >
            {stages.map((s, i) => (
              <option key={i} value={i}>
                {i + 1} · {s}
              </option>
            ))}
          </select>
        </label>
        <button onClick={() => show("Lưới")}>Làm ở ô {d.cursor + 1}</button>
        <button
          onClick={() =>
            play(arrangePiece(d, 0, m?.length ?? [8, 4, 4, 8, 16, 16][stage]))
          }
        >
          Nghe đoạn này
        </button>
      </div>
      <p>
        {m?.aim ??
          [
            "Tạo vòng tám ô có khoảng nghỉ và một điểm nhấn.",
            "So hai nốt kết trên câu hai đến bốn ô.",
            "Chọn bass và giữ nốt chung trong bốn ô.",
            "Tách hai lớp trong tám ô rồi sửa một điểm.",
            "Tạo hai phần, so A/B và kiểm tệp xuất.",
            "Đổi giọng hoặc tốc độ rồi viết lại một ô.",
          ][stage]}
      </p>
      <label>
        Quyết định của tôi · tự khai
        <input
          maxLength={500}
          value={d.reflection ?? ""}
          onChange={(e) => patch({ reflection: e.target.value })}
        />
      </label>
      <div className="fd-row">
        <button
          aria-pressed={!!d.self_listened}
          onClick={() => patch({ self_listened: !d.self_listened })}
        >
          Tôi đã nghe lại
        </button>
        {stage < 5 ? (
          <button disabled={dirty || !take} onClick={() => choose(stage + 1)}>
            Dùng bản này ở mốc tiếp
          </button>
        ) : (
          <Link to="/learn/demo">Thử demo 60–90 giây</Link>
        )}
      </div>
      {dirty && (
        <p>
          Lưu nháp trước khi đổi mốc để giữ ghi chú. Bằng chứng bên dưới thuộc
          bản đã lưu.
        </p>
      )}
      {take && m ? (
        <>
          <h3>
            Bản {take.revision} ·{" "}
            {m.observed ? "Có dữ kiện kỹ thuật" : "Cần kiểm thêm"}
          </h3>
          <p>{m.facts}</p>
          {(take.data.milestone ?? 0) === stage && (
            <p>
              Tự khai ·{" "}
              {take.data.self_listened ? "đã nghe" : "chưa xác nhận nghe"} ·{" "}
              {take.data.reflection || "chưa có nhận xét"}
            </p>
          )}
          <p>
            Chưa có đánh giá của người nghe.{" "}
            {m.observed ? "Hãy thử một đề mới." : m.remedy}
          </p>
          {!dirty && (
            <Link
              to={"/learn/self/" + m.unit}
              state={{
                book,
                resumeStudy: true,
                pieceResume: {
                  revision: take.revision,
                  cursor: m.focus - 1,
                  stage,
                },
              }}
            >
              Bài bù · ô {m.focus} · {m.unit}
            </Link>
          )}
        </>
      ) : (
        <p>
          Lưu nháp để đối chiếu lưới. Chọn Từ trống nếu tự viết, khai mức trợ
          giúp rồi nộp bản riêng.
        </p>
      )}
      <details>
        <summary>Bằng chứng theo kỹ năng</summary>
        {error && <p role="alert">Chưa đọc được lịch sử.</p>}
        {plans.map((r) => {
          const application = {
            grid: 0,
            ear: 0,
            scale: 1,
            interval: 1,
            chord: 2,
            repair: 3,
          }[r.skill];
          return (
            <p key={r.skill}>
              <Link
                to={
                  "/learn/foundation/practice?skill=" +
                  r.skill +
                  "&seed=" +
                  r.seed
                }
              >
                {skills[r.skill]}
              </Link>{" "}
              · {r.viewed ? "đã xem" : "chưa ghi nhận xem"} ·{" "}
              {r.helped ? "có hỗ trợ" : "chưa ghi hỗ trợ"} · tự làm đúng{" "}
              {r.independent} đề {r.skill==="scale" && <span>phím · {r.formulas} công thức · {r.recognized} đề nghe · {take?.milestones[1]?.observed?"đã đổi nốt kết trong giọng":"chưa kiểm câu nhạc"}</span>} {r.confirmation ? "· cần xác nhận lại" : ""} ·{" "}
              {take?.milestones[application]?.observed
                ? "có sản phẩm liên quan"
                : "chưa kiểm vận dụng"}{" "}
              ·{" "}
              {r.verified === 3
                ? "đã ôn 7 ngày"
                : r.verified === 2
                  ? "đã ôn 48 giờ"
                  : "chưa ôn đạt"}
            </p>
          );
        })}
      </details>
    </>
  );
}
