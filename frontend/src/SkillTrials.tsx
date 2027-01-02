import { request } from "./http";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import type {
  Notebook,
  PageKey,
  PageRow,
  TrialReview,
  ReviewPlan,
  DrillPrompt,
  DrillFeedback,
} from "./models";
import { keys } from "./FoundationSound";
import type { Playback } from "./audio";
import { initMix, mixdown, sequence, events } from "./productionAudio";
import type { ProductionData } from "./productionDelivery";
import { problems } from "./productionDelivery";

const skills = ["grid", "scale", "chord", "line", "form", "mix"];
export const namesOfTrials = [
  "Nhịp",
  "Giọng",
  "Hòa âm",
  "Giai điệu",
  "Bố cục",
  "Mix và xuất",
];
const trialSteps = [1, 0, 3, 3, 5, 6];
const instructions = [
  "Nghe phách, tìm khoảng nghỉ rồi đặt lại đầu và đuôi nốt trên lưới.",
  "Dựng tám phím. Tìm bậc bị đổi bằng cách hát từng bước.",
  "Dựng theo bậc. Kiểm nốt đáy rồi giữ một phím qua hai khối.",
  "So câu đầu với câu đáp ở hai ô đầu. Giữ tiết tấu, đổi đích hoặc giữ hướng và đổi nhịp.",
  "So trước và sau mốc chuyển. Thử thay mật độ mà không tăng mức tổng.",
  "Tìm lớp lấn ở mốc đầu. Hạ một fader. Xuất WAV và đối chiếu lại ở Kiểm bản giao.",
];
export function SkillTrials({
  book,
  plans,
}: {
  book: Notebook;
  plans: ReviewPlan[];
}) {
  const [i, pick] = useState(0);
  const row = plans.find((r) => r.skill === skills[i]);
  const target = "/learn/foundation/practice?skill=" + skills[i] + "&seed=";
  const project = "/learn/foundation/production";
  return (
    <details>
      <summary>Sáu bài thử ngắn</summary>
      <label>
        Kỹ năng muốn thử
        <select value={i} onChange={(e) => pick(+e.target.value)}>
          {namesOfTrials.map((x, n) => (
            <option value={n} key={x}>
              {x}
            </option>
          ))}
        </select>
      </label>
      <p>{instructions[i]}</p>
      <div className="fd-row">
        {[true, false].map((guided) =>
          !guided && i < 3 && !row?.challenge ? (
            <small key="none">Đang giữ đề ôn hoặc không còn đề mới.</small>
          ) : (
            <Link
              key={String(guided)}
              to={
                i < 3
                  ? target +
                    (guided ? 0 : row?.challenge) +
                    (guided ? "" : "&mode=exam")
                  : project
              }
              state={{ foundationBook: book, trial: i, guided }}
            >
              {guided ? "Làm theo" : "Đề tự làm"}
            </Link>
          ),
        )}
        <Link
          to={project}
          state={{ foundationBook: book, trial: i, apply: true }}
        >
          Vận dụng trong dự án
        </Link>
      </div>
    </details>
  );
}
export function Diagnose({
  skill,
  seed,
  values,
  prompt,
  result,
  play,
}: {
  skill: string;
  seed: number;
  values: number[];
  prompt: DrillPrompt;
  result?: DrillFeedback;
  play: (p: Playback) => void;
}) {
  const [choice, pick] = useState(-1);
  if (seed < 2000 || seed >= 3000) return null;
  if (skill === "grid") {
    const notes = prompt.sounds[0].notes;
    const rest =
      choice >= 0 &&
      !notes.some(
        (n) => n.tick < 120 * (choice + 1) && n.tick + n.length > 120 * choice,
      );
    return (
      <>
        <label>
          Bước nghỉ nghe được
          <select value={choice} onChange={(e) => pick(+e.target.value)}>
            <option value={-1}>Chọn</option>
            {Array.from({ length: 16 }, (_, i) => (
              <option key={i} value={i}>
                {i + 1}
              </option>
            ))}
          </select>
        </label>
        {choice >= 0 && result && (
          <p>
            {rest
              ? "Đúng khoảng trống trên lưới."
              : "Đầu hoặc đuôi nốt đi qua đây. Gõ bốn bước trong phách này rồi thử lại."}
          </p>
        )}
      </>
    );
  }
  if (skill !== "scale") return null;
  const offset =
    seed % 2 ? [0, 2, 3, 5, 7, 8, 10, 12] : [0, 2, 4, 5, 7, 9, 11, 12];
  const correct = offset.map((n) => prompt.anchor + n);
  const index = 1 + (seed % 6);
  const wrong = values.findIndex((v, j) => v !== correct[j]);
  return (
    <>
      {result && wrong >= 0 && (
        <button
          onClick={() =>
            play(keys(values.slice(Math.max(0, wrong - 1), wrong + 2)))
          }
        >
          Nghe từ bước lệch
        </button>
      )}
      {result?.code === "ok" && (
        <>
          <button
            onClick={() =>
              play(keys(correct.map((n, i) => (i === index ? n + 1 : n))))
            }
          >
            Nghe thang âm có một bậc lệch
          </button>
          <label>
            Bậc lệch
            <select value={choice} onChange={(e) => pick(+e.target.value)}>
              <option value={-1}>Chọn</option>
              {offset.map((_, i) => (
                <option key={i} value={i}>
                  {i + 1}
                </option>
              ))}
            </select>
          </label>
          {choice >= 0 && (
            <p>
              {choice === index
                ? "Đúng vị trí. Thử hạ một bán âm."
                : "So từng cặp phím liền bậc rồi nghe lại."}
            </p>
          )}
        </>
      )}
    </>
  );
}

export function ProjectTrial({
  d,
  start,
  load,
  change,
  play,
  book,
  rows,
  save,
  heard,
}: {
  book: PageKey;
  rows: PageRow[];
  save: (x: ProductionData) => Promise<boolean>;
  heard: string;
  d: ProductionData;
  start: { trial?: number; guided?: boolean; apply?: boolean };
  load: (d: ProductionData) => void;
  change: (d: Partial<ProductionData>) => void;
  play: (a: ReturnType<typeof mixdown>, label: string) => void;
}) {
  const i = start.trial ?? Number(d.text.trial);
  const [clock, show] = useState<TrialReview[]>();
  const [saved, notify] = useState("");
  const { project, profile, lane } = book;
  useEffect(() => {
    if (!skills[i]) return;
    let live = true;
    request<TrialReview[]>("production/trials", "POST", {
      project,
      profile,
      lane,
    })
      .then((r) => {
        if (live) show(r);
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [project, profile, lane, i, rows]);
  const plan = clock?.find((x) => x.skill === skills[i]);
  if (!Number.isInteger(i) || !skills[i]) return null;
  const guided = start.guided ?? d.text.trialHelp === "yes";
  function prepare() {
    if (start.apply) {
      change({ step: trialSteps[i], text: { ...d.text, transfer: skills[i] } });
      return;
    }
    const m = initMix();
    notify("");
    const variant =
      1 +
      Math.max(
        d.text.trial === String(i) ? Number(d.text.variant) || 0 : 0,
        ...rows.map((x) => {
          const t = JSON.parse(x.payload).text;
          return t.trial === String(i) ? Number(t.variant) || 0 : 0;
        }),
      );
    m.piece.bpm = guided ? 96 : 88 + (variant % 5) * 6;
    m.hats = 2;
    for (const b of m.piece.bars) {
      b.kick = 5;
      b.clap = 10;
      b.bass = [1, 0, 0, 0];
      b.harmony = 1;
    }
    m.piece.bars[0].melody = guided
      ? [1, 2, 0, 3]
      : [3 + (variant % 5), 0, 2, 1];
    m.piece.bars[1].melody = [...m.piece.bars[0].melody];
    m.sections = [
      { name: "Mở", from: 1, bars: 4, shape: "full" },
      { name: "Đáp", from: 1, bars: 4, shape: "full" },
    ];
    const target = guided ? 5 : [0, 3, 4, 1, 2][variant % 5];
    if (i === 5) m.gain[target] = 11;
    if (i === 4 && !guided) {
      for (const bar of m.piece.bars) {
        bar.kick = [1, 5, 9, 13][variant % 4];
        bar.clap = variant % 2 ? 2 : 8;
      }
    }
    const material = JSON.stringify(
      i === 5
        ? [target]
        : i === 4
          ? [m.piece.bars[0].kick, m.piece.bars[0].clap]
          : m.piece.bars[0].melody,
    );
    load({
      mix: m,
      capture: structuredClone(m),
      source: 0,
      rate: 44100,
      step: trialSteps[i],
      unit: "Ô",
      marks: [1, 5],
      text: {
        material,
        variant: String(variant),
        trial: String(i),
        trialHelp: guided ? "yes" : "no",
      },
    });
  }
  const m = d.mix;
  const a = events(m, 0).filter((n) => n.layer === "Dẫn"),
    b = events(m, 1).filter((n) => n.layer === "Dẫn");
  const first = sequence(m, 0, 4),
    second = sequence(m, 4, 4);
  const sameRhythm =
    a.map((n) => n.tick).join() === b.map((n) => n.tick).join();
  const high = m.gain.findIndex((g) => g > 6);
  const samePitches =
    a.map((n) => n.pitch).join() === b.map((n) => n.pitch).join();
  const match =
    i === 3
      ? a.length && b.length && sameRhythm !== samePitches
      : i === 4
        ? first.length !== second.length &&
          m.sections[0].bars === 4 &&
          m.master === 0
        : high < 0 &&
          !!d.check &&
          d.text.reloaded === d.check.proof.digest &&
          !problems(d).length;
  const audition = ["", "", "", "Hai vế chậm", "Qua mốc", "So bản đã sửa"][i];
  const listened = heard.startsWith("Đã nghe " + audition + " ·");
  return (
    <details open>
      <summary>Thử · {namesOfTrials[i]}</summary>
      <p>{instructions[i]}</p>
      {start.trial !== undefined && (
        <button onClick={prepare}>
          {start.apply
            ? "Mở công cụ trên bản này"
            : "Dùng bài thử thay nháp · lưu bản đang làm trước"}
        </button>
      )}
      {plan && (
        <small>
          Tự ghi · {plan.distinct} chất liệu khác nhau.{" "}
          {plan.due
            ? "Ôn " +
              (plan.round === 1 ? "48 giờ" : "7 ngày") +
              " · " +
              new Date(plan.due * 1000).toLocaleString("vi-VN")
            : "Chưa có lượt đến hạn"}
        </small>
      )}
      {d.text.trial === String(i) &&
        guided === (d.text.trialHelp === "yes") &&
        !start.apply && (
          <>
            {guided && (
              <p>
                {
                  [
                    "",
                    "",
                    "",
                    "Ở ô 2, đổi nốt cuối sang bậc 1.",
                    "Chọn Bớt lớp ở đoạn Mở. So lại điểm vào của Đáp.",
                    "Giảm mức Dẫn từ +11 về 0 dB rồi so lại.",
                  ][i]
                }
              </p>
            )}
            {i === 3 && (
              <>
                <button
                  onClick={() =>
                    play(
                      mixdown(
                        { ...m, piece: { ...m.piece, bpm: 72 } },
                        0,
                        2,
                        "Dẫn",
                        true,
                      ),
                      "Hai vế chậm",
                    )
                  }
                >
                  Nghe chậm hai vế
                </button>
                <p>
                  {!a.length || !b.length
                    ? "Chưa đủ bằng chứng"
                    : (sameRhythm ? "Giữ vị trí đầu nốt" : "Khác nhịp") +
                      " · MIDI cuối " +
                      a.at(-1)?.pitch +
                      " → " +
                      b.at(-1)?.pitch +
                      ". Tự giải thích ý đồ."}
                </p>
              </>
            )}
            {i === 4 && (
              <>
                <button onClick={() => play(mixdown(m, 3, 2), "Qua mốc")}>
                  Nghe qua ô 4 → 5
                </button>
                <p>
                  Số lần vào nốt · {first.length} → {second.length}. Nếu ngang
                  nhau, nghe âm vực hoặc khoảng nghỉ.
                </p>
              </>
            )}
            {i === 5 && (
              <p>
                {high >= 0
                  ? "Có một fader được đẩy cao trong bài thử. Solo từng lớp rồi so A/B."
                  : (problems(d)[0] ??
                    "Có số đo. Hãy xác nhận WAV mới và nghe lại cả mốc 2.")}
              </p>
            )}
            {i === 5 && (
              <button onClick={() => play(mixdown(m, 0, 2), audition)}>
                Nghe sau khi sửa
              </button>
            )}
            <p>
              {match
                ? "Có thay đổi đo được. Tự nghe lại rồi giải thích."
                : i === 3
                  ? "Giữ một trong hai yếu tố, cao độ hoặc vị trí đầu nốt. Thay yếu tố kia."
                  : i === 4
                    ? "Thử đổi số lần vào nốt ở một bên. Giữ mốc sau ô 4."
                    : "Xuất WAV mới rồi nạp vào Đối chiếu WAV để kiểm đúng nguồn."}
            </p>
            <label>
              Tôi giữ gì và thay gì
              <input
                maxLength={320}
                value={d.text.reflection ?? ""}
                onChange={(e) =>
                  change({ text: { ...d.text, reflection: e.target.value } })
                }
              />
            </label>
            {!guided && d.text.trialHelp === "no" && (
              <button
                disabled={!match || !listened || !d.text.reflection?.trim()}
                onClick={async () => {
                  if (
                    await save({
                      ...d,
                      projectId: d.projectId ?? crypto.randomUUID(),
                      text: { ...d.text, selfTrial: skills[i] },
                    })
                  )
                    notify("Đã ghi lượt tự luyện. Đổi chất liệu khi thử lại.");
                }}
              >
                Lưu lượt sau khi nghe trọn đoạn
              </button>
            )}
            {saved && <output>{saved}</output>}
            <small>
              Bản luyện · {guided ? "có trợ giúp" : "tự thử"}. Lưu phiên bản để
              xem lại. Không tự cấp mức.
            </small>
          </>
        )}
    </details>
  );
}
