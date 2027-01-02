import {SessionFocus} from "./SessionFocus"
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Play, Settings2 } from "lucide-react";
import { nextAction, repeats } from "./practice17";
import { localDay, localDate } from "./studyReview";
import { styleBriefs } from "./styleBriefs";
import { request } from "./http";
import type {
  UnitCard,
  RecordEntry,
  Calendar,
  Library,
  WorkLog,
} from "./models";
import {
  studyPlan,
  starts,
  choose,
  situation,
  destination,
  studyMinutes,
  demoGoal,
} from "./studyDecision";
import { last } from "./studyMemory";
import { jobs, selected, bookOf, sameBook } from "./work16";
import { TodayMiniStudio } from "./TodayMiniStudio";
import { PracticeReasons } from "./StudyHome";
import { currentBook } from "./FoundationBook";
import type { PieceTake, ReviewPlan } from "./models";

const PREFS_KEY = "study.preferences.10";
const QUESTIONS = [
  ["Bạn đã từng sử dụng DAW chưa?", ["Chưa từng", "Đã thử", "Đã làm beat"]],
  ["Bạn dùng DAW nào?", ["FL Studio", "Chưa cài", "DAW khác"]],
  ["Bạn muốn học thể loại nào?", styleBriefs.map((s) => s[0])],
  [
    "Bạn có thiết bị gì?",
    ["Chuột và loa", "Tai nghe", "Bàn phím MIDI", "Chưa có đầu ra"],
  ],
  ["Bạn có bao nhiêu phút mỗi ngày?", ["15", "30", "45", "60", "90"]],
  [
    "Mục tiêu hiện tại?",
    ["Nghe tiếng đầu tiên", "Làm beat", "Hoàn thiện demo"],
  ],
] as const;

function readPrefs() {
  try {
    const value = JSON.parse(localStorage.getItem(PREFS_KEY) || "null");
    if (value === "skip") return [];
    if (
      Array.isArray(value) &&
      value.length === QUESTIONS.length &&
      QUESTIONS.every((q, i) => (q[1] as readonly string[]).includes(value[i]))
    )
      return value as string[];
  } catch {
    /* Optional browser preferences. */
  }
  return null;
}

export function TodayHeroCard({ data }: { data: Library }) {
  const [chosenMinutes,setChosenMinutes]=useState<number>()
  const [material, pick] = useState(situation);
  const [project] = useState(() => selected());
  const [work, setWork] = useState<WorkLog>();
  const [recent] = useState<ReturnType<typeof last>>(() => {
    const saved = last();
    if (!project || sameBook(saved.book, project)) return saved;
    return { book: bookOf(project), id: "", name: "" };
  });
  const [cards, setCards] = useState<UnitCard[]>([]);
  const [rows, setRows] = useState<RecordEntry[]>([]);
  const [week, setWeek] = useState<Calendar | null>();
  const [error, fail] = useState(false);
  const [settings, set] = useState(readPrefs);
  const [open, ask] = useState(false);
  const [temporary, warn] = useState(false);
  const [loaded, ready] = useState(!recent.book);
  const [attempt, retry] = useState(0);
  const [piece, resumePiece] = useState<PieceTake>();
  const [reviewSkill, suggest] = useState<ReviewPlan>();
  useEffect(() => {
    const key = currentBook();
    let live = true;
    request<PieceTake[]>("foundation/piece","POST",key).then(list=>{
      if (live) resumePiece(list.at(-1));
    }).catch(()=>{ /* Existing study links stay available offline. */ });
    request<ReviewPlan[]>("foundation/reviews","POST",key).then(list=>{
      if(live)suggest(list.filter(x=>x.ready).sort((a,b)=>a.due-b.due)[0]);
    }).catch(()=>{ /* No due claim without a readable notebook. */ });
    return ()=>{live=false};
  }, []);

  useEffect(() => {
    let live = true;
    request<UnitCard[]>("self/index")
      .then((c) => {
        if (!live) return;
        if (!c.length || (recent.id && !c.some((u) => u.id === recent.id))) {
          fail(true);
          return;
        }
        setCards(c);
      })
      .catch(() => {
        if (live) fail(true);
      });
    if (project)
      request<WorkLog>("projects16/read", "POST", project)
        .then((w) => {
          if (!live) return;
          if (w.versions.length) setWork(w);
          else fail(true);
        })
        .catch(() => {
          if (live) fail(true);
        });
    if (recent.book)
      request<RecordEntry[]>("self/read", "POST", recent.book)
        .then((r) => {
          if (live) {
            setRows(r);
            if (recent.id && !r.some((x) => x.entry.unit === recent.id))
              fail(true);
          }
        })
        .catch(() => {
          if (live) fail(true);
        })
        .finally(() => {
          if (live) ready(true);
        });
    request<Calendar>("calendar?day=")
      .then((w) => {
        if (live) setWeek(w);
      })
      .catch(() => {
        if (live) setWeek(null);
      });
    return () => {
      live = false;
    };
  }, [recent, attempt, project]);

  if (error || !loaded || !cards.length || (project && !work)) {
    return (
      <div className="study10 todayHeroCard isLoading">
        <section className="journey10" aria-label="Tự làm nhạc">
          {error ? (
            <div className="todayHeroRecovery">
              <p role="alert">
                Chưa đọc được sổ hoặc mục lục trong thư viện này. Kiểm tra kết
                nối với ứng dụng trên máy và tên sổ trước khi học tiếp.
              </p>
              <div className="links10">
                <button
                  onClick={() => {
                    ready(!recent.book);
                    fail(false);
                    setCards([]);
                    setRows([]);
                    retry((n) => n + 1);
                  }}
                >
                  Thử đọc lại
                </button>
                <Link to="/learn/self">Mở mục lục</Link>
                {project && (
                  <Link to={jobs[project.kind].url}>Kiểm tra tên sổ dự án</Link>
                )}
              </div>
            </div>
          ) : (
            <p role="status">
              {recent.book
                ? "Đang kiểm tra sổ và bước đã lưu…"
                : "Đang đọc giáo trình…"}
            </p>
          )}
        </section>
      </div>
    );
  }

  function store(values: string[]) {
    const to = destination(values, "");
    const sel = values.length
      ? (Object.keys(starts).find((k) => starts[k] === to) ?? demoGoal)
      : "";
    set(values);
    pick(sel);
    choose(sel);
    ask(false);
    try {
      localStorage.setItem(
        PREFS_KEY,
        JSON.stringify(values.length ? values : "skip"),
      );
      warn(false);
    } catch {
      warn(true);
    }
  }

  const [, daw, style, device, minutes, goal] = settings ?? [];
  const first = destination(settings ?? [], material);
  const route = first.startsWith("/") || !first;
  const explicit = !!material || (!!settings?.length && !rows.length && !work);
  const {
    unit,
    card,
    current,
    action,
    checked,
    dues,
    due,
    draft,
    focusProject,
  } = studyPlan(cards, rows, recent.id, first, Date.now(), explicit, !!work);
  const alternate = route && unit === first;
  const special = !first
    ? "Hoàn thiện demo · Bạn có gì rồi?"
    : first === "/learn/try"
      ? "Thử làm nhạc ngay"
      : "Luyện tai riêng";
  const back = draft?.unit ?? recent.id;
  const hint = styleBriefs.find((s) => s[0] === style)?.[1];
  const active = !!recent.book && !!rows.length;
  const version = work?.versions.at(-1);
  const job = work && jobs[work.key.kind];
  const hasSketch = !!piece && !piece.submitted && !explicit && !draft &&
    (!version || Date.parse(piece.saved) >= Date.parse(version.saved));
  const focus = job && version && focusProject && !hasSketch;
  const review =
    work && repeats(work).find((t) => t.at >= Date.now() - 86400000);
  const resume = {
    resumeStudy: true,
    book: recent.book,
    fromWork: project?.kind,
    anchor: recent.id,
  };
  const target = alternate
    ? first || "/learn/self?start=demo"
    : "/learn/self/" +
      unit +
      (style ? "?style=" + encodeURIComponent(style) : "");
  const count = data.lessons.filter((x) => x.steps === 3).length;
  const sessionMins = minutes || (focus ? 15 : card ? studyMinutes(card) : 15);
  const weekText = week
    ? "Tuần này · " +
      week.week.reduce((n, d) => n + (d.actual ?? 0), 0) +
      " phút đã ghi"
    : week === null
      ? "Chưa đọc được lịch tuần"
      : "Đang đọc lịch tuần…";

  const pillStyleLabel = focus
    ? "Mẫu nghe riêng · 108.0 BPM"
    : style ? `${style} · 108.0 BPM` : "Pop R&B · 108.0 BPM";
  const pillGoalLabel = goal || (daw && daw !== material ? daw : "FL Studio");

  return (
    <div className="study10 todayHeroCard">
      <div className="journey10 todayHeroGrid">
        {/* Left Column: Focused Title, Compact Config Pill Strip & Primary Actions */}
        <div className="todayHeroLeft">
          <div className="todayEyebrowRow">
            <i className="amberPulseDot" aria-hidden="true" />
            <small className="todayEyebrow">
              PRIVATE STUDIO LOUNGE · HÔM NAY
            </small>
            <h1 className="srOnly">Hôm nay</h1>
          </div>

          {focus ? (
            <>
              <small className="heroBookContext studioMono">
                Sản phẩm đang làm · {project?.profile} / {project?.project} ·
                bản {version.revision}
              </small>
              <h2>
                {job.name} · {job.steps[version.data.stage]}
              </h2>
              <p className="heroSubtitle">
                {work?.practice?.resume
                  ? work.practice.status + " · mở lại đúng bước đã lưu."
                  : work && nextAction(version.data, work.key.kind)}
              </p>
            </>
          ) : (
            <>
              <h2>
                {hasSketch ? "Tiếp tục bản 16 ô" : alternate
                  ? special
                  : (card?.goal ?? (recent.name || "Thử làm nhạc ngay"))}
              </h2>
              <p className="heroSubtitle">
                {hasSketch ? "Mở nháp ở ô " + (piece.data.cursor + 1) + " và thử một thay đổi ở phần hai." : alternate
                  ? !first
                    ? "Chọn vòng lặp, bố cục hoặc bản thu để đi tiếp."
                    : first === "/learn/try" ? "10–15 phút · Bỏ một tiếng vỗ ở ô cuối, nghe khoảng nghỉ rồi lưu bản bạn chọn." : "Tập nhận ra thay đổi bằng tai."
                  : (card?.listen ??
                    "Mở dự án mới, kiểm tra đầu ra ở mức nhỏ và tập dừng chủ động.")}
              </p>
              {current && (
                <small className="heroStepStatus studioMono">
                  {current.product && current.product + " · "}Bước{" "}
                  {(current.step ?? 0) + 1}
                  {current.help > 0
                    ? " · Đã dùng gợi ý mức " + current.help
                    : ""}
                </small>
              )}
            </>
          )}

          <SessionFocus prefs={settings} piece={piece} onBudget={setChosenMinutes} primary={!focus && !active && !alternate && !explicit && !draft && !settings?.length}/>
          <div className="heroConfigPillBar">
            <span className="cfgPill amber studioMono">{pillStyleLabel}</span>
            <span className="cfgPill">{pillGoalLabel}</span>

            {!open && (
              <label className="cfgPill selectPill">
                <span className="srOnly">
                  Bạn đang có gì hoặc muốn tập gì?
                </span>
                <select
                  aria-label="Bạn đang có gì hoặc muốn tập gì?"
                  value={material}
                  onChange={(e) => {
                    pick(e.target.value);
                    warn(!choose(e.target.value));
                  }}
                >
                  <option value="">Theo sổ và lịch ôn</option>
                  {material === demoGoal && <option>{demoGoal}</option>}
                  {Object.keys(starts).map((k) => (
                    <option key={k}>{k}</option>
                  ))}
                </select>
              </label>
            )}

            <button
              type="button"
              className="cfgPill goalTriggerBtn"
              aria-expanded={open}
              onClick={() => ask(!open)}
            >
              <Settings2 aria-hidden="true" />
              <span>{settings?.length ? "Đổi mục tiêu" : "Chọn lộ trình"}</span>
            </button>
          </div>

          {hint && (
            <p className="heroCompactHint">
              {daw !== "FL Studio"
                ? "Dùng phòng nghe trình duyệt (tên nút theo FL Studio). "
                : ""}
              {device === "Chưa có đầu ra"
                ? "Xem đường tín hiệu trước, hoãn phần xác nhận bằng tai."
                : device === "Bàn phím MIDI"
                  ? "Thử cùng một nốt với hai lực gõ."
                  : "Dùng chuột vẽ nốt, không cần mua bàn phím MIDI."}{" "}
              {hint}
            </p>
          )}

          {unit === "A01.10" && (
            <p className="heroCompactHint">
              Bài nền gợi ý · <Link to="/learn/self/A01.01">A01.01</Link> ·{" "}
              <Link to="/learn/self/A01.02">A01.02</Link>
            </p>
          )}

          {/* Primary CTA & Clean Entry Links */}
          <div className="heroCtaRow links10">
            {focus ? (
              <>
                <Link
                  className="action10 heroPrimaryCta"
                  state={{
                    workKey: project,
                    workCoach: work?.practice?.resume,
                  }}
                  to={job.url}
                >
                  <Play aria-hidden="true" />
                  <span>
                    {work?.practice?.resume
                      ? "Tiếp tục nháp Coach →"
                      : "Tiếp tục dự án →"}
                  </span>
                </Link>
                {project &&
                  !work?.practice?.resume &&
                  ["beat", "demo", "brief"].includes(project.kind) && (
                    <Link
                      className="heroSecondaryBtn"
                      state={{ workKey: project, workCoach: true }}
                      to={job.url}
                    >
                      Mở Coach tại bước này
                    </Link>
                  )}
              </>
            ) : (
              <Link
                className={
                  "action10 heroPrimaryCta" +
                  (active && unit === recent.id ? " continueSelf" : "")
                }
                state={active || project ? resume : undefined}
                onClick={() => {
                  if (!alternate) choose("");
                }}
                to={hasSketch?"/learn/foundation/piece":target}
              >
                <Play aria-hidden="true" />
                <span>
                  {hasSketch?"Mở nháp":alternate ? special : action + " · " + unit}
                  {!hasSketch&&active ? " · " + recent.book?.project : ""} →
                </span>
              </Link>
            )}

            <Link
              className={
                "heroSecondaryBtn" + (!active ? " continueSelf" : "")
              }
              state={recent.book ? resume : undefined}
              to="/learn/self"
            >
              Mục lục 350 bài
            </Link>

            <Link className="heroGhostLink" to="/learn/foundation">Buổi đầu FL · Thử sức</Link>
            <Link className="heroGhostLink" to="/learn/foundation/path">Nhạc lý từ đầu · 6 chặng</Link>
            <Link className="heroGhostLink" to="/learn/foundation/practice?skill=ear&seed=4000">Luyện tai nhanh</Link>
            <Link className="heroGhostLink" to="/learn/foundation/production">Sản xuất và bàn giao</Link>
            <Link className="heroGhostLink" to={reviewSkill?"/learn/foundation/practice?skill="+reviewSkill.skill+"&seed="+reviewSkill.seed+"&mode=exam":"/learn/foundation/practice"}>{reviewSkill?"Đến hạn ôn · "+reviewSkill.last?.lesson:"Luyện và ôn từng kỹ năng"}</Link>
            {piece&&!hasSketch&&<Link className="heroGhostLink" to="/learn/foundation/piece">Bản 16 ô</Link>}
            {target !== "/learn/try" && !focus && (
              <Link className="heroGhostLink" to="/learn/try">
                Thử làm nhạc ngay
              </Link>
            )}

            {job && !focus && (
              <Link
                className="heroGhostLink"
                state={{ workKey: project }}
                to={job.url}
                onClick={() => choose("")}
              >
                Về dự án · {project?.project}
              </Link>
            )}

            {active && back && unit !== back && (
              <Link
                className="heroGhostLink continueSelf"
                to={"/learn/self/" + back}
                state={resume}
                onClick={() => choose("")}
              >
                Mở lại · {back}
              </Link>
            )}

            <Link className="heroGhostLink" to="/learn">
              Hành trình của tôi
            </Link>
          </div>

          {focus && <PracticeReasons work={work} />}
          {review && work?.practice && (
            <small className="heroReviewNote">
              <Link to={"/progress/calendar?day=" + localDay(review.at)}>
                Ôn sau {review.label} · {localDate(review.at)}
              </Link>
            </small>
          )}
          {temporary && (
            <small className="heroReviewNote">
              Lựa chọn chỉ có hiệu lực ở trang này.
            </small>
          )}
        </div>

        {/* Right Column: Interactive Mini Studio Preview (Real 108 BPM Groove + 60fps Canvas) */}
        <TodayMiniStudio
          sessionMinutes={chosenMinutes??sessionMins}
          dueCount={dues.length}
          dueUnit={due?.unit}
          dueLabel={due?.label}
          resumeState={resume}
          onClearChoice={() => choose("")}
          checkedUnits={checked}
          completedSkills={count}
          totalSkills={data.lessons.length}
          weekText={weekText}
        />
      </div>

      {/* Compact Popover Panel for "Chọn lộ trình" / "Đổi mục tiêu" (6 Selects) */}
      {open && (
        <form
          className="todayGoalPopover"
          onSubmit={(e) => {
            e.preventDefault();
            const values = new FormData(e.currentTarget);
            store(QUESTIONS.map((_, i) => String(values.get(String(i)))));
          }}
        >
          <div className="goalPopoverGrid">
            {QUESTIONS.map(([qLabel, options], i) => (
              <label key={qLabel}>
                <span>{qLabel}</span>
                <select
                  name={String(i)}
                  defaultValue={settings?.[i] ?? options[0]}
                >
                  {options.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </label>
            ))}
          </div>
          <div className="goalPopoverActions">
            <button type="submit" className="goalApplyBtn">
              Áp dụng trên máy
            </button>
            <button
              type="button"
              className="goalSkipBtn"
              onClick={() => store([])}
            >
              Bỏ qua
            </button>
          </div>
        </form>
      )}
    </div>
  );
}
