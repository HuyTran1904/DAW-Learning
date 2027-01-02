import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { currentBook } from "./FoundationBook";
import { request } from "./http";
import { route, type Receipt, place, viewed } from "./dawExchange";
import type { Notebook, PageRow, TrialReview } from "./models";
import "./styles/daw-practice.css";

function useEvidence(book: Notebook, lane: string) {
  const [items, set] = useState<{ item: Receipt; date: string }[]>([]),
    [reviews, list] = useState<TrialReview[]>([]),
    [error, warn] = useState("");
  useEffect(() => {
    if (!lane) return;
    let live = true;
    const k = { ...book, lane: "daw-" + lane };
    Promise.all([
      request<PageRow[]>("production/read", "POST", k),
      request<TrialReview[]>("production/trials", "POST", k),
    ])
      .then(([rows, stats]) => {
        if (live) {
          set(
            rows.map((r) => ({
              item: JSON.parse(r.payload) as Receipt,
              date: r.saved,
            })),
          );
          list(stats);
          warn("");
        }
      })
      .catch(() => {
        if (live) warn("Chưa đọc được sổ.");
      });
    return () => {
      live = false;
    };
  }, [book, lane]);
  return { items, reviews, error };
}
const skills = [
  "Mở đoạn",
  "Groove",
  "Kick và bass",
  "Hòa âm",
  "Mix và bố cục",
  "Bàn giao",
];
export function DawReminder({ book, lane }: { book: Notebook; lane: string }) {
  const { items, reviews } = useEvidence(book, lane);
  const due = reviews.find((r) => r.due > 0 && r.due * 1000 <= Date.now());
  const weak = items.at(-1)?.item;
  const skill = due
    ? +due.skill
    : weak &&
        (weak.drill?.correct === false ||
          weak.decision?.includes("lại") ||
          weak.plan.help)
      ? weak.plan.lesson
      : 0;
  return skill ? (
    <Link
      to={route(lane) + "&lesson=" + skill}
      state={{ foundationBook: book }}
    >
      {due ? "Đến hạn ôn" : "Thử lại"} · {skills[skill - 1]} · chọn chất liệu
      khác
    </Link>
  ) : null;
}
function Entries({ book, lane }: { book: Notebook; lane: string }) {
  const { items, reviews, error } = useEvidence(book, lane);
  return (
    <>
      {error || (!items.length ? "Chưa có lượt lưu." : "")}
      {skills.map((skill, i) => {
        const rows = items.filter((x) => x.item.plan.lesson === i + 1);
        const review = reviews.find((x) => +x.skill === i + 1);
        return rows.length ? (
          <details key={skill}>
            <summary>
              {skill} · {rows.length} lượt
            </summary>
            {review && (
              <p>
                {review.distinct} nguồn tự khai ·{" "}
                {review.due
                  ? "Hẹn ôn " +
                    new Date(review.due * 1000).toLocaleString("vi-VN")
                  : review.round === 3
                    ? "Đã ôn hai mốc"
                    : "Chưa có hẹn"}
              </p>
            )}
            {rows.map(({ item: x, date }, idx) => {
              const p = x.plan;
              const mode =
                x.kind === "out"
                  ? "Đã xuất"
                  : x.kind === "return"
                    ? "Có tệp về"
                    : x.drill
                      ? x.drill.correct
                        ? "Phát hiện đúng"
                        : "Cần nghe lại"
                      : "Web";
              return (
                <article key={x.id}>
                  <Link
                    to={route(lane) + "&id=" + x.id}
                    state={{ foundationBook: book }}
                  >
                    {new Date(date).toLocaleString("vi-VN")} · {mode} ·{" "}
                    {place(x)}
                  </Link>
                  <p>
                    {x.job
                      ? ["Kế hoạch", "Sửa bài", "Kiểm giao"]
                          .map(
                            (t, k) =>
                              t +
                              (x.job!.help.includes(k)
                                ? " có hỗ trợ"
                                : " không mở gợi ý"),
                          )
                          .join(" · ")
                      : x.kind === "out"
                        ? "Chờ bản về"
                        : p.help
                          ? "Có hỗ trợ"
                          : (p.mode ?? "Không mở gợi ý") + " · tự khai"}{" "}
                    {x.decision}
                  </p>
                  {idx > 0 &&
                    rows
                      .slice(0, idx)
                      .some((r) => r.item.plan.source !== p.source) && (
                      <small>Đổi nguồn luyện, chưa xác minh dự án mới.</small>
                    )}
                  <p>{x.reason}</p>
                  <small>{x.delta?.slice(0, 4).join(" · ")}</small>
                </article>
              );
            })}
          </details>
        ) : (
          (() => {
            try {
              return localStorage.getItem(viewed(book, lane, i + 1)) ? (
                <p key={skill}>{skill} · Đã xem hướng dẫn</p>
              ) : null;
            } catch {
              return null;
            }
          })()
        );
      })}
    </>
  );
}
export function DawLedger() {
  const ref = useRef<HTMLDialogElement>(null);
  const [book] = useState(currentBook),
    [lane, change] = useState("pop"),
    [shown, show] = useState(false);
  return (
    <div className="dawLedger">
      <button
        onClick={() => {
          show(true);
          ref.current?.showModal();
        }}
      >
        Sổ thực hành DAW · {book.project}
      </button>
      <dialog ref={ref} onClose={() => show(false)} aria-label="Sổ bằng chứng">
        <button onClick={() => ref.current?.close()}>Đóng · Esc</button>
        <h2>Sổ thực hành · {book.project}</h2>
        <label>
          Đề luyện
          <select value={lane} onChange={(ev) => change(ev.target.value)}>
            {["pop", "rap", "house", "final"].map((k, i) => (
              <option key={k} value={k}>
                {["Pop", "Rap", "House", "Tốt nghiệp"][i]}
              </option>
            ))}
          </select>
        </label>
        <p>
          Chỉ xem hướng dẫn chưa tạo bằng chứng. Mỗi lượt giữ phiên bản riêng,
          không chứng nhận nghề hoặc sử dụng FL Studio.
        </p>
        {shown && <Entries key={lane} book={book} lane={lane} />}
      </dialog>
    </div>
  );
}
