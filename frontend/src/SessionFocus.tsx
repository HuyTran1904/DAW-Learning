import { usePlayer } from "./audio";
import { arrangePiece } from "./foundationScore";
import { useEffect, useState, useRef } from "react";
import { Link, useLocation } from "react-router-dom";
import type {
  Notebook,
  ReviewPlan,
  PieceData,
  PieceTake,
  PageRow,
} from "./models";
import type { ProductionData } from "./productionDelivery";
import { currentBook } from "./FoundationBook";
import { request } from "./http";
import { DawReminder } from "./DawLedger";
import { resumeKey, route as practiceRoute } from "./dawExchange";
import "./styles/session-focus.css";

export type ReturnPoint = {
  book: Notebook;
  kind: "piece" | "production";
  lane?: string;
  revision: number;
  step: number;
  cursor: number;
  tab: string;
  hint: string;
  heard: string;
  mark?: number;
  draft?: PieceData | ProductionData;
  compare?: number;
};
const id = (b: Notebook, kind: string) =>
  JSON.stringify([
    "learn.resume",
    b.profile.trim().toLowerCase(),
    b.project.trim().toLowerCase(),
    kind,
  ]);
export function readLocal<T>(key: string, otherwise: T): T {
  try {
    return JSON.parse(localStorage.getItem(key) ?? "null") ?? otherwise;
  } catch {
    return otherwise;
  }
}
export function persist(key: string, value: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}
export function recordPoint(x: ReturnPoint) {
  return persist(id(x.book, "work"), x);
}
export const backTo = (x: ReturnPoint) =>
  "/learn/foundation/" + x.kind + (x.lane ? "?lane=" + x.lane : "");
export function SessionTools({
  book,
  skill,
}: {
  book: Notebook;
  skill?: ReviewPlan["skill"];
}) {
  const key = id(book, "budget");
  const [minutes, pick] = useState(() => readLocal(key, 10));
  const [plans, list] = useState<ReviewPlan[]>([]);
  useEffect(() => {
    let live = true;
    request<ReviewPlan[]>("foundation/reviews", "POST", book)
      .then((rows) => {
        if (live) list(rows);
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [book]);
  const due = plans.find((x) => x.skill === skill && x.ready && !x.exhausted);
  return (
    <details>
      <summary>
        Buổi học · {minutes} phút{due ? " · có bài ôn" : ""}
      </summary>
      <label>
        Thời lượng gợi ý
        <select
          value={minutes}
          onChange={(e) => {
            pick(+e.target.value);
            persist(key, +e.target.value);
          }}
        >
          {[10, 25, 45].map((n) => (
            <option key={n} value={n}>
              {n} phút
            </option>
          ))}
        </select>
      </label>
      {due && (
        <p>
          Lưu nháp trước khi ôn.{" "}
          <Link
            to={
              "/learn/foundation/practice?skill=" +
              skill +
              "&seed=" +
              due.seed +
              "&mode=exam"
            }
            state={{ foundationBook: book }}
          >
            Ôn ngắn phần này rồi trở lại
          </Link>
        </p>
      )}
      <Link to="/today">Tổng kết buổi học</Link>
    </details>
  );
}

function SessionPlayer({ point }: { point: ReturnPoint }) {
  const p = usePlayer();
  const token = useRef(0);
  const [message, say] = useState("");
  useEffect(
    () => () => {
      token.current++;
    },
    [],
  );
  function stop() {
    token.current++;
    p.stop();
  }
  async function listen(previous: boolean) {
    stop();
    const task = token.current;
    const which = previous ? "Trước" : "Sau",
      index = point.revision - (previous && !point.draft ? 2 : 1);
    try {
      if (point.kind === "piece") {
        const rows = await request<PieceTake[]>(
          "foundation/piece",
          "POST",
          point.book,
        );
        if (token.current !== task) return;
        const d =
          (!previous && (point.draft as PieceData)) || rows[index]?.data;
        if (!d) throw Error("Chưa có phiên bản trước.");
        const score = arrangePiece(d, Math.min(12, point.cursor), 4);
        if (!score.notes.length) throw Error("Bốn ô này chưa có tiếng.");
        p.play(score, which, false);
      } else {
        const rows = await request<PageRow[]>("production/read", "POST", {
          ...point.book,
          lane: point.lane,
        });
        const d =
          (!previous && (point.draft as ProductionData)) ||
          (rows[index] && JSON.parse(rows[index].payload));
        if (!d) throw Error("Chưa có phiên bản trước.");
        const { bounce, markers } = await import("./productionDelivery");
        const { monitor } = await import("./productionAudio");
        const audio = await bounce(d);
        const start = Math.round(markers(d)[point.mark ?? 0] * audio.rate);
        if (token.current !== task) return;
        if (start < 0 || start >= audio.channels[0].length)
          throw Error("Mốc ngoài bản. Mở sổ để đặt lại.");
        p.playPcm(
          monitor({
            ...audio,
            channels: audio.channels.map((c) =>
              c.slice(start, start + audio.rate * 6),
            ),
          }),
          audio.rate,
          which,
        );
      }
      say(
        which +
          " · " +
          (!previous && point.draft ? "nháp" : "bản " + (index + 1)),
      );
    } catch (e) {
      if (token.current === task) say((e as Error).message);
    }
  }
  return (
    <div className="sessionLine">
      <button
        disabled={point.revision < (point.draft ? 1 : 2)}
        onClick={() => listen(true)}
      >
        Nghe trước
      </button>
      <button onClick={() => listen(false)}>Nghe sau</button>
      <button onClick={stop}>Dừng so</button>
      <small>{p.deviceError || message}</small>
    </div>
  );
}
export function BackToSession({ book }: { book: Notebook }) {
  const point = readLocal<ReturnPoint | null>(id(book, "work"), null);
  if (!point) return null;
  return (
    <Link
      to={backTo(point)}
      state={{ foundationBook: book, returnPoint: point }}
    >
      Về {book.project} · bản {point.revision} · ô {point.cursor + 1}
    </Link>
  );
}
const paths = [
  "Theo sổ",
  "Chưa biết nhạc",
  "Biết DAW, cần nhạc lý",
  "Biết nhạc, mới dùng DAW",
  "Đã có bản phối",
];
const plans = [
  ["Nghe nhịp rồi đổi một cú vỗ ở ô 4. Lưu nháp để so.", "piece"],
  ["Nghe nhịp rồi đổi một cú vỗ ở ô 4. Lưu nháp để so.", "piece"],
  [
    "Dựng tám phím rồi sửa bước lệch đầu tiên. Lưu lượt tự luyện.",
    "practice?skill=scale&seed=2000",
  ],
  [
    "Đưa nhịp từ Pattern sang Playlist. Tự kiểm điểm vào trong FL Studio.",
    "start",
  ],
  [
    "Đánh dấu câu cuối và điểm chuyển. Lưu hai mốc trên bản của bạn.",
    "production",
  ],
];
export function chooseSession(
  goal: number,
  point: ReturnPoint | null,
  rows: ReviewPlan[],
  mins: number,
) {
  const due = rows
    .filter((x) => x.ready && !x.exhausted)
    .sort((a, b) => a.due - b.due)[0];
  const review =
    due && "practice?skill=" + due.skill + "&seed=" + due.seed + "&mode=exam";
  if (!goal && point)
    return {
      target: backTo(point),
      label: "Tiếp tục buổi học",
      why:
        point.book.profile +
        " / " +
        point.book.project +
        " · " +
        point.tab +
        " · ô " +
        (point.cursor + 1) +
        (point.mark !== undefined ? " · mốc " + (point.mark + 1) : "") +
        " · " +
        (point.draft ? "nháp từ " : "") +
        "bản " +
        point.revision,
      point,
      review,
    };
  if (!goal && due)
    return {
      target: "/learn/foundation/" + review,
      label: "Ôn ngắn",
      why: "Đã tới hạn · " + due.stage + ". Nghe và tự làm một đề khác.",
    };
  const repeated = rows.find((r) => r.recurring && r.challenge);
  if (!goal && repeated)
    return {
      target:
        "/learn/foundation/practice?skill=" +
        repeated.skill +
        "&seed=" +
        repeated.challenge,
      label: "Sửa đúng chỗ",
      why:
        "Hai đề khác nhau cùng vướng. " +
        (repeated.recurring === "duration"
          ? "Bạn đặt đúng đầu nốt. Nghe lại đuôi và tập trường độ."
          : repeated.correction),
    };
  const scale = rows.find((r) => r.skill === "scale");
  if (!goal && scale?.formulas && !scale.independent && scale.challenge)
    return {
      target: "/learn/foundation/practice?skill=scale&seed=" + scale.challenge,
      label: "Dựng trên phím",
      why: "Đã nhớ công thức, chưa tự dựng đúng trên phím. So từng khoảng.",
    };
  const theory = rows.find((r) => r.independent > 0 && !r.recognized);
  if (!goal && theory)
    return {
      target: "/learn/foundation/practice?skill=" + theory.skill + "&seed=3000",
      label: "Thử bằng tai",
      why: "Có bài dựng đúng. Chưa có lượt nhận biết bằng tai cho kỹ năng này.",
    };
  if (
    !goal &&
    rows.some((r) => r.recognized) &&
    !rows.some((r) => r.independent)
  )
    return {
      target: "/learn/foundation/start",
      label: "Thử trong FL Studio",
      why: "Đã có lượt nghe đúng. Chưa đủ bằng chứng thao tác DAW. Đưa một Pattern vào Playlist rồi tự kiểm.",
    };
  const [why, path] = plans[goal] ?? plans[0];
  return {
    target: "/learn/foundation/" + path,
    label: "Bắt đầu buổi học",
    why:
      why +
      (mins === 25
        ? " So thêm một phương án."
        : mins === 45
          ? " Làm lại ở đoạn khác rồi xuất bản nghe."
          : ""),
    review,
  };
}
export function SessionFocus({
  prefs,
  piece,
  onBudget,
  primary,
}: {
  primary: boolean;
  onBudget: (n: number) => void;
  prefs: string[] | null;
  piece?: PieceTake;
}) {
  const [book] = useState(currentBook);
  const pref = id(book, "budget");
  const [minutes, budget] = useState(() =>
    readLocal(pref, prefs?.[4] === "45" ? 45 : 10),
  );
  useEffect(() => onBudget(minutes), [minutes, onBudget]);
  const [goal, set] = useState(0);
  const [rows, list] = useState<ReviewPlan[]>([]);
  const [conflict, warn] = useState(false);
  const [point] = useState(() =>
    readLocal<ReturnPoint | null>(id(book, "work"), null),
  );
  const [practice] = useState(() =>
    readLocal<{
      skill: string;
      seed: number;
      heard: number;
      hint: number;
      exam: boolean;
    } | null>(id(book, "round"), null),
  );
  const current =
    point ??
    (piece
      ? {
          kind: "piece" as const,
          book,
          revision: piece.revision,
          cursor: piece.data.cursor,
          step: piece.data.milestone ?? 0,
          tab: "Lưới",
          hint: "",
          heard: "",
        }
      : null);
  useEffect(() => {
    let live = true;
    request<ReviewPlan[]>("foundation/reviews", "POST", book)
      .then((x) => {
        if (live) list(x);
      })
      .catch(() => {});
    if (point)
      request<(PageRow | PieceTake)[]>(
        point.kind === "piece" ? "foundation/piece" : "production/read",
        "POST",
        point.lane ? { ...book, lane: point.lane } : book,
      )
        .then((x) => {
          if (live) warn(x.length !== point.revision);
        })
        .catch(() => {});
    return () => {
      live = false;
    };
  }, [point, book]);
  const dawResume = readLocal<{
    lane: string;
    id: string;
    lesson: number;
    first: number;
    kind: string;
    place?: string;
  } | null>(resumeKey(book), null);
  const entry = chooseSession(goal, current, rows, minutes);
  return (
    <div className="sessionFocus" data-primary={!!goal || primary}>
      <div className="sessionLine">
        <select
          aria-label="Thời gian buổi học"
          value={minutes}
          onChange={(e) => {
            budget(+e.target.value);
            persist(pref, +e.target.value);
          }}
        >
          {[10, 25, 45].map((n) => (
            <option value={n} key={n}>
              {n} phút
            </option>
          ))}
        </select>
        <select
          aria-label="Lối vào buổi học"
          value={goal}
          onChange={(e) => set(+e.target.value)}
        >
          {paths.map((v, i) => (
            <option key={v} value={i}>
              {v}
            </option>
          ))}
        </select>
        <Link
          className="sessionStart"
          to={entry.target}
          state={{
            foundationBook: book,
            returnPoint: entry.point,
            sessionMinutes: minutes,
          }}
        >
          {entry.label}
        </Link>
      </div>
      <p>{entry.why}</p>
      <Link
        to={
          practiceRoute(dawResume?.lane ?? "pop") +
          (dawResume ? "&id=" + dawResume.id : "")
        }
        state={{ foundationBook: book }}
      >
        {dawResume
          ? (dawResume.kind === "out" ? "Tiếp lần xuất" : "Xem buổi") +
            " " +
            dawResume.lesson +
            " · " +
            (dawResume.place ?? "ô " + dawResume.first)
          : "Thực hành trong FL Studio"}{" "}
        ·{" "}
        {minutes === 10
          ? "Sửa một lỗi"
          : minutes === 25
            ? "So hai cách"
            : "Xuất, sửa và nhập lại"}
      </Link>
      {dawResume && <DawReminder book={book} lane={dawResume.lane} />}
      {entry.point && conflict && (
        <p role="alert">
          Sổ đã đổi. Tiếp tục sẽ mở bản cũ để lưu thành bản mới.{" "}
          <Link to={entry.target} state={{ foundationBook: book }}>
            Mở bản mới nhất
          </Link>
        </p>
      )}
      <details>
        <summary>Vì sao mình học bài này? · Cuối buổi</summary>
        <p>
          {goal
            ? "Theo mục tiêu vừa chọn."
            : current
              ? "Ưu tiên đúng sổ đang làm."
              : rows.some((r) => r.ready)
                ? "Có bài đến hạn."
                : "Bắt đầu với một thay đổi nghe được."}{" "}
          Thời gian chỉ gợi ý.
        </p>
        {current && (
          <p>
            {current.revision
              ? "Đã lưu bản " + current.revision
              : "Chưa lưu bản"}{" "}
            · {current.heard || "Chưa xác nhận đã nghe"} · {current.hint}. Mở
            lại để so A/B.{" "}
            {current.revision < (current.draft ? 1 : 2) &&
              "Chưa đủ hai phiên bản."}
          </p>
        )}
        {current && <SessionPlayer point={current} />}
        {entry.review && (
          <Link
            to={"/learn/foundation/" + entry.review}
            state={{ foundationBook: book }}
          >
            Ôn ngắn rồi trở về đúng ô · có thể hoãn trong bài
          </Link>
        )}
        <Link to="/learn/foundation/practice" state={{ foundationBook: book }}>
          Mở Tự luyện → Sáu bài thử ngắn
        </Link>
        {rows.some((r) => r.independent) && (
          <p>
            Đã tự làm đúng ·{" "}
            {rows
              .filter((r) => r.independent)
              .map((r) => r.stage)
              .join(" · ")}
            . Cần ôn ·{" "}
            {rows.find((r) => r.ready)?.stage ??
              rows.find((r) => r.recurring)?.correction ??
              "chưa có mốc đến hạn"}
          </p>
        )}
        {!rows.some((r) => r.independent) && (
          <p>Chưa đủ bằng chứng tự làm. Thử một đề chưa xem, không mở gợi ý.</p>
        )}
        {practice && (
          <p>
            <Link
              to={
                "/learn/foundation/practice?skill=" +
                practice.skill +
                "&seed=" +
                practice.seed +
                (practice.exam ? "&mode=exam" : "")
              }
              state={{ foundationBook: book }}
            >
              Trở lại bài luyện · trợ giúp mức {practice.hint}
            </Link>{" "}
            ·{" "}
            {practice.heard
              ? "Đã nghe một phần, nghe lại khi làm tiếp"
              : "Chưa nghe trọn mẫu"}
          </p>
        )}
      </details>
    </div>
  );
}
export function useRoundPoint(
  book: Notebook,
  skill: string,
  seed: number,
  hint: number,
  heard: number,
  exam: boolean,
  ready: boolean,
) {
  const route = useLocation();
  useEffect(() => {
    if (ready)
      persist(id(book, "round"), {
        skill,
        seed,
        hint,
        heard,
        exam,
        path: route.pathname,
      });
  }, [book, skill, seed, hint, heard, exam, ready, route.pathname]);
}
