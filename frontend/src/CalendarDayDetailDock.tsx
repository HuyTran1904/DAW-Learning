import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Check,
  ChevronRight,
  Disc3,
  Headphones,
  Plus,
} from "lucide-react";
import { CalendarStudy } from "./CalendarStudy";
import type { Calendar as CalendarData, Day, Plan, Target } from "./models";

export type DockTab = "plan" | "journal";
export type AccordionKey = "journal" | "plan" | "target" | null;

const WEEKDAY_VN = [
  "CHỦ NHẬT",
  "THỨ HAI",
  "THỨ BA",
  "THỨ TƯ",
  "THỨ NĂM",
  "THỨ SÁU",
  "THỨ BẢY",
] as const;

const BUDGET_FIELDS: ReadonlyArray<[keyof Plan, string]> = [
  ["total", "Tổng phút"],
  ["piano", "Piano"],
  ["it", "IT"],
  ["vocal", "Thanh nhạc"],
];

const TARGET_FIELDS: ReadonlyArray<[keyof Target, string]> = [
  ["minutes", "Phút Production"],
  ["active", "Ngày thực học"],
  ["ear", "Ngày luyện tai"],
  ["quiz", "Ngày làm quiz"],
  ["exports", "Ngày lưu bản xuất"],
];

function vietnameseWeekday(iso: string): string {
  const dow = new Date(iso + "T12:00:00Z").getUTCDay();
  return WEEKDAY_VN[dow] ?? "BUỔI HỌC";
}

function classifyBlockBadge(reason: string): { label: string; tone: "warn" | "base" } {
  const lower = reason.toLowerCase();
  if (lower.includes("chưa đúng") || lower.includes("làm lại") || lower.includes("ôn")) {
    return { label: "Cần làm lại", tone: "warn" };
  }
  return { label: "Nền tảng", tone: "base" };
}

function formValues<T extends Plan | Target>(defaults: T, form: FormData) {
  return Object.fromEntries(
    Object.keys(defaults).map((k) => [
      k,
      k === "goal" ? String(form.get(k) ?? "") : Number(form.get(k)),
    ]),
  );
}

export function CalendarDayDetailDock({
  data,
  current,
  dockTab,
  openSection,
  busy,
  status,
  onChangeTab,
  onToggleSection,
  onSave,
  onQuickLog15,
}: {
  data: CalendarData;
  current: Day;
  dockTab: DockTab;
  openSection: AccordionKey;
  busy: boolean;
  status: string;
  onChangeTab: (tab: DockTab) => void;
  onToggleSection: (key: Exclude<AccordionKey, null>) => void;
  onSave: (action: "journal" | "plan" | "target", payload: unknown) => Promise<void>;
  onQuickLog15: () => void;
}) {
  const [checkedKeys, setCheckedKeys] = useState<Record<string, boolean>>({});
  const day = data.selected;
  const isToday = day === data.today;
  const canEditJournal = day <= data.today;
  const loggedMins = current.actual ?? 0;
  const plannedMins = data.blocks.reduce((sum, b) => sum + b.minutes, 0);
  const sessionBudget = Math.max(
    plannedMins + data.free,
    current.budget ?? 0,
    0,
  );
  const plannedShare =
    sessionBudget > 0
      ? Math.min(100, Math.round((plannedMins / sessionBudget) * 100))
      : 0;
  const freeShare =
    sessionBudget > 0
      ? Math.min(100 - plannedShare, Math.round((data.free / sessionBudget) * 100))
      : 0;

  function toggleTaskCheck(key: string) {
    setCheckedKeys((prev) => ({ ...prev, [key]: !prev[key] }));
  }

  return (
    <aside className="calDetailDock calmCard" aria-label={`Buổi học ngày ${day}`}>
      <div className="calDockHead silkyWarmHead">
        <div className="calDockTopRow">
          <div className="calDockDateCol">
            <span className="calDockEyebrow">
              {vietnameseWeekday(day)} · BUỔI HỌC
            </span>
            <div className="calDockDateLine">
              <strong className="calDockDateVal">{day}</strong>
              {isToday && <span className="calDockTodayBadge">Hôm nay</span>}
            </div>
          </div>

          <div className="calDockLoggedCol">
            <span className="calDockLoggedLabel">Đã tự ghi</span>
            <strong
              className={
                "calDockLoggedVal" + (loggedMins > 0 ? " isLogged" : "")
              }
            >
              {loggedMins} phút
            </strong>
          </div>
        </div>

        <div className="calBudgetSummary">
          <div className="calBudgetLabels">
            <span>
              Quỹ buổi học: <strong>{sessionBudget}p</strong>
            </span>
            <span>Còn {data.free} phút tự luyện</span>
          </div>
          <div className="calBudgetBar" aria-hidden="true">
            <span
              className="calBudgetPlanned"
              style={{ width: `${plannedShare}%` }}
            />
            <span
              className="calBudgetFree"
              style={{ width: `${freeShare}%` }}
            />
          </div>
        </div>

        <div
          className="calSegmented"
          role="tablist"
          aria-label="Chế độ chi tiết ngày"
          data-active={dockTab}
        >
          <span className="calSegmentPill" aria-hidden="true" />
          <button
            type="button"
            role="tab"
            aria-selected={dockTab === "plan"}
            className={"calSegmentBtn" + (dockTab === "plan" ? " isActive" : "")}
            onClick={() => onChangeTab("plan")}
          >
            Kế hoạch ngày
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={dockTab === "journal"}
            className={
              "calSegmentBtn" + (dockTab === "journal" ? " isActive" : "")
            }
            onClick={() => onChangeTab("journal")}
          >
            Nhật ký &amp; Chỉ tiêu
          </button>
        </div>
      </div>

      <div className="calDockBody">
        <div key={day} className="calDockAnimatedContent">
          {dockTab === "plan" && (
            <div className="calPlanPane">
              <CalendarStudy day={day} />

              {data.blocks.length === 0 && data.reviews.length === 0 ? (
                <div className="calEmptyPlan calmSubpanel">
                  <p>
                    Chưa có bài xếp lịch tự động cho ngày này. Bạn có thể tự
                    luyện hoặc mở lộ trình 65 kỹ năng.
                  </p>
                  <Link className="calInlineAction" to="/learn">
                    <span>Mở lộ trình 65 kỹ năng</span>
                    <ArrowRight size={13} aria-hidden="true" />
                  </Link>
                </div>
              ) : (
                <div className="calTasksStack">
                  {data.blocks.map((block, index) => {
                    const key = `${day}-${block.skill}-${index}`;
                    const checked = Boolean(checkedKeys[key]);
                    const badge = classifyBlockBadge(block.reason);
                    return (
                      <article
                        key={key}
                        className={
                          "calTaskCard calmSubpanel" +
                          (checked ? " isChecked" : "")
                        }
                      >
                        <div className="calTaskTop">
                          <div className="calTaskBadges">
                            <span className="calDurationPill">
                              {block.minutes} phút
                            </span>
                            <span
                              className={
                                "calStatusPill " +
                                (badge.tone === "warn" ? "isWarn" : "isBase")
                              }
                            >
                              {badge.label}
                            </span>
                          </div>
                          <button
                            type="button"
                            className={
                              "calCheckCircle" + (checked ? " isChecked" : "")
                            }
                            aria-pressed={checked}
                            aria-label={`Đánh dấu hoàn thành ${block.action}`}
                            onClick={() => toggleTaskCheck(key)}
                          >
                            {checked && <Check size={11} aria-hidden="true" />}
                          </button>
                        </div>

                        <h3 className="calTaskTitle">{block.action}</h3>
                        <p className="calTaskReason">{block.reason}</p>

                        <div className="calTaskFooter">
                          <span className="calTaskMeta">
                            Lộ trình · {day}
                          </span>
                          <Link
                            className="calTaskLink"
                            to={"/learn/" + block.skill}
                          >
                            <span>
                              {badge.tone === "warn" ? "Mở bài" : "Bắt đầu"}
                            </span>
                            <ArrowRight size={13} aria-hidden="true" />
                          </Link>
                        </div>
                      </article>
                    );
                  })}

                  {data.reviews.map((topic) => (
                    <article
                      key={topic}
                      className="calTaskCard calmSubpanel calReviewCard"
                    >
                      <div className="calTaskTop">
                        <div className="calTaskBadges">
                          <span className="calDurationPill">
                            <Headphones size={11} aria-hidden="true" />
                            <span>Luyện tai</span>
                          </span>
                          <span className="calStatusPill isWarn">Đến hạn ôn</span>
                        </div>
                      </div>
                      <h3 className="calTaskTitle">Ôn luyện tai · {topic}</h3>
                      <div className="calTaskFooter">
                        <span className="calTaskMeta">Phòng tập · {day}</span>
                        <Link
                          className="calTaskLink"
                          to={"/practice/ear?topic=" + encodeURIComponent(topic)}
                        >
                          <span>Luyện ngay</span>
                          <ArrowRight size={13} aria-hidden="true" />
                        </Link>
                      </div>
                    </article>
                  ))}
                </div>
              )}

              {current.exports.length > 0 && (
                <div className="calExportsBox calmSubpanel">
                  <span className="calExportsTitle">
                    <Disc3 size={13} aria-hidden="true" />
                    <span>Bản xuất trong ngày</span>
                  </span>
                  <ul className="calExportsList">
                    {current.exports.map((item) => (
                      <li key={item}>Đã xuất · {item}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          <div
            className={
              "calAccordionsSection" +
              (dockTab === "journal" ? " isPrimaryPane" : " isCompactAccess")
            }
          >
            {dockTab === "plan" && (
              <div className="calCompactDivider">
                <span>Thiết lập &amp; Nhật ký nhanh</span>
              </div>
            )}

            {canEditJournal && (
              <div
                className={
                  "calAccordionItem calmSubpanel" +
                  (openSection === "journal" ? " isOpen" : "")
                }
              >
                <button
                  type="button"
                  className="calAccordionTrigger"
                  aria-expanded={openSection === "journal"}
                  onClick={() => onToggleSection("journal")}
                >
                  <span className="calAccordionLeft">
                    <ChevronRight
                      size={14}
                      className="calAccordionChevron"
                      aria-hidden="true"
                    />
                    <span className="calAccordionTitle">Nhật ký ngày</span>
                  </span>
                  <span className="calAccordionHint">
                    {loggedMins}p · {current.note ? "Có ghi chú" : "Trống"}
                  </span>
                </button>

                <div className="calAccordionPanel">
                  <div className="calAccordionInner">
                    <form
                      key={`${day}-j-${current.actual ?? "n"}-${current.note}`}
                      className="calForm"
                      onSubmit={(e) => {
                        e.preventDefault();
                        const f = new FormData(e.currentTarget);
                        void onSave("journal", {
                          actual: Number(f.get("actual")),
                          note: String(f.get("note") ?? ""),
                          expected: current.actual,
                          expected_note: current.note,
                        });
                      }}
                    >
                      <label className="calField">
                        <span>Tổng phút đã học</span>
                        <input
                          type="number"
                          name="actual"
                          min={0}
                          max={1440}
                          required
                          disabled={busy}
                          defaultValue={current.actual ?? 0}
                        />
                      </label>

                      <label className="calField">
                        <span>Ghi chú ngày</span>
                        <textarea
                          name="note"
                          rows={3}
                          maxLength={2000}
                          disabled={busy}
                          placeholder="Ghi ngắn điểm vừa nghe ra hoặc chỗ cần tập lại…"
                          defaultValue={current.note}
                        />
                      </label>

                      <div className="calFormActions">
                        <button
                          type="submit"
                          className="calSaveBtn"
                          disabled={busy}
                        >
                          Lưu nhật ký
                        </button>
                      </div>
                    </form>
                  </div>
                </div>
              </div>
            )}

            <div
              className={
                "calAccordionItem calmSubpanel" +
                (openSection === "plan" ? " isOpen" : "")
              }
            >
              <button
                type="button"
                className="calAccordionTrigger"
                aria-expanded={openSection === "plan"}
                onClick={() => onToggleSection("plan")}
              >
                <span className="calAccordionLeft">
                  <ChevronRight
                    size={14}
                    className="calAccordionChevron"
                    aria-hidden="true"
                  />
                  <span className="calAccordionTitle">
                    Quỹ thời gian và mục tiêu
                  </span>
                </span>
                <span className="calAccordionHint">{data.plan.total}p/ngày</span>
              </button>

              <div className="calAccordionPanel">
                <div className="calAccordionInner">
                  <form
                    key={`${day}-p-${data.plan.total}-${data.plan.piano}-${data.plan.it}-${data.plan.vocal}-${data.plan.goal}`}
                    className="calForm"
                    onSubmit={(e) => {
                      e.preventDefault();
                      void onSave(
                        "plan",
                        formValues(data.plan, new FormData(e.currentTarget)),
                      );
                    }}
                  >
                    <div className="calFieldGrid">
                      {BUDGET_FIELDS.map(([key, label]) => (
                        <label key={key} className="calField">
                          <span>{label}</span>
                          <input
                            type="number"
                            name={key}
                            min={0}
                            max={1440}
                            required
                            disabled={busy}
                            defaultValue={data.plan[key]}
                          />
                        </label>
                      ))}
                    </div>

                    <label className="calField">
                      <span>Mục tiêu tuần</span>
                      <textarea
                        name="goal"
                        rows={2}
                        maxLength={500}
                        disabled={busy}
                        placeholder="Ví dụ: Giữ chắc clap phách 2 & 4"
                        defaultValue={data.plan.goal}
                      />
                    </label>

                    <div className="calFormActions">
                      <button
                        type="submit"
                        className="calSaveBtn"
                        disabled={busy}
                      >
                        Lưu kế hoạch
                      </button>
                    </div>
                  </form>
                </div>
              </div>
            </div>

            <div
              className={
                "calAccordionItem calmSubpanel" +
                (openSection === "target" ? " isOpen" : "")
              }
            >
              <button
                type="button"
                className="calAccordionTrigger"
                aria-expanded={openSection === "target"}
                onClick={() => onToggleSection("target")}
              >
                <span className="calAccordionLeft">
                  <ChevronRight
                    size={14}
                    className="calAccordionChevron"
                    aria-hidden="true"
                  />
                  <span className="calAccordionTitle">Chỉ tiêu tuần</span>
                </span>
                <span className="calAccordionHint">
                  {data.target.minutes}p · {data.target.active} ngày
                </span>
              </button>

              <div className="calAccordionPanel">
                <div className="calAccordionInner">
                  <form
                    key={`${day}-t-${data.target.minutes}-${data.target.active}-${data.target.ear}-${data.target.quiz}-${data.target.exports}`}
                    className="calForm"
                    onSubmit={(e) => {
                      e.preventDefault();
                      void onSave("target", {
                        target: formValues(
                          data.target,
                          new FormData(e.currentTarget),
                        ),
                        expected: data.target,
                      });
                    }}
                  >
                    <div className="calFieldGrid">
                      {TARGET_FIELDS.map(([key, label]) => (
                        <label key={key} className="calField">
                          <span>{label}</span>
                          <input
                            type="number"
                            name={key}
                            min={0}
                            max={key === "minutes" ? 10080 : 7}
                            required
                            disabled={busy}
                            defaultValue={data.target[key]}
                          />
                        </label>
                      ))}
                    </div>

                    <div className="calFormActions">
                      <button
                        type="submit"
                        className="calSaveBtn"
                        disabled={busy}
                      >
                        Lưu chỉ tiêu
                      </button>
                    </div>
                  </form>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <footer className="calDockFooter">
        <span className="calDockStatus" role="status">
          {status || "Thao tác nhanh cho ngày đang chọn"}
        </span>
        <button
          type="button"
          className="calQuickMiniBtn"
          disabled={busy || !canEditJournal}
          onClick={onQuickLog15}
        >
          <Plus size={12} aria-hidden="true" />
          <span>15p tự luyện</span>
        </button>
      </footer>
    </aside>
  );
}
