import type { RefObject } from "react";
import { CoachBook14 } from "./PracticeMemory";
import { Inspection14 } from "./Inspection14";
import { CoachMemory, type Prefs } from "./CoachMemory";
import { PracticeComparison } from "./RecallPanel";
import { ReviewBook } from "./ReviewBook";
import { CoachNotebook } from "./CoachNotebook";
import { StudioReview } from "./StudioReview";
import { CoachEngineBar, type InferenceDevice, type OllamaModel } from "./CoachEngineBar";
import type { Analysis, Lesson } from "./models";
import type { reviewSchedule } from "./reviewSchedule";

type MeterState = {
  tempo: string;
  beats: string;
  beat_unit: string;
  first_beat: string;
};

type Props = {
  ear: boolean;
  blind: boolean;
  focus: boolean;
  scope: number;
  epoch: number;
  busy: boolean;
  file?: File;
  data?: Analysis;
  knowledge: boolean;
  genre: string;
  teacher: boolean;
  local: boolean;
  rerank: boolean;
  model: OllamaModel;
  device: InferenceDevice;
  prefs: Prefs;
  openHistory: boolean;
  lessons: Lesson[];
  turns: { question: string; summary: string }[];
  stats: ReturnType<typeof reviewSchedule>;
  meter: MeterState;
  expanded: boolean;
  version?: File;
  aligned: boolean;
  bInput: RefObject<HTMLInputElement | null>;
  stop?: () => void;
  reset: (keepPlayer?: boolean, keepChat?: boolean) => void;
  enable: (v: boolean) => void;
  rank: (v: boolean) => void;
  chooseModel: (m: OllamaModel) => void;
  place: (d: InferenceDevice) => void;
  setPrefs: (next: Prefs | ((p: Prefs) => Prefs)) => void;
  forget: () => void;
  clearTurn: () => void;
  resumeLoop: (composition: NonNullable<Prefs["loop"]>) => void;
  setMeter: (m: MeterState) => void;
  review: (topic?: string) => void;
  expand: (v: boolean) => void;
  removeB: () => void;
  chooseB: (f?: File) => void;
  confirmAligned: (v: boolean) => void;
  submitB: (b?: File) => Promise<void>;
};

export function MixCoachDrawers({
  ear,
  blind,
  focus,
  scope,
  epoch,
  busy,
  file,
  data,
  knowledge,
  genre,
  teacher,
  local,
  rerank,
  model,
  device,
  prefs,
  openHistory,
  lessons,
  turns,
  stats,
  meter,
  expanded,
  version,
  aligned,
  bInput,
  stop,
  reset,
  enable,
  rank,
  chooseModel,
  place,
  setPrefs,
  forget,
  resumeLoop,
  setMeter,
  review,
  expand,
  removeB,
  chooseB,
  confirmAligned,
  submitB,
}: Props) {
  return (
    <div className="calmCoachUtilityStack">
      {!ear && !blind && !focus && (
        <CoachEngineBar
          teacher={teacher}
          local={local}
          rerank={rerank}
          model={model}
          device={device}
          onToggleLocal={(checked) => {
            reset();
            enable(checked);
          }}
          onToggleRerank={(checked) => {
            reset();
            rank(checked);
          }}
          onChangeModel={(m) => {
            reset();
            chooseModel(m);
          }}
          onChangeDevice={(d) => {
            reset();
            place(d);
          }}
          onApplyPreset40={() => {
            reset();
            chooseModel("qwen2.5:0.5b");
            place("cpu");
            rank(false);
          }}
        />
      )}

      {file && !knowledge && (
        <details
          className="calmDockDrawer"
          key={epoch + "-" + scope}
          onToggle={(e) => {
            expand(e.currentTarget.open);
            if (!e.currentTarget.open) removeB();
          }}
        >
          <summary>Đo lại bản B</summary>
          <p>
            So sánh A/B · Xuất cùng vùng Playlist và cùng tempo, giữ khoảng lặng
            đầu. Chỉ thay một yếu tố.
          </p>
          {expanded && (
            <label>
              Chọn bản B
              <input
                ref={bInput}
                type="file"
                accept=".wav,.flac,.mp3"
                onChange={(e) => {
                  reset();
                  chooseB(e.target.files?.[0]);
                  confirmAligned(false);
                }}
              />
            </label>
          )}
          <label className="calmCheckRow">
            <input
              type="checkbox"
              checked={aligned}
              onChange={(e) => {
                reset();
                confirmAligned(e.target.checked);
              }}
            />{" "}
            Tôi đã căn cùng mốc
          </label>
          <div className="tools">
            {version && (
              <button type="button" onClick={removeB}>
                Bỏ B · {version.name.slice(0, 32)}
              </button>
            )}
            <button
              disabled={busy || !expanded || !version || !aligned}
              onClick={() => void submitB(version)}
            >
              Đối chiếu tại mốc A
            </button>
          </div>
        </details>
      )}

      {!ear && !blind && !focus && (
        <div className="coachDrawersGrid">
          <Inspection14
            key={JSON.stringify([
              "inspection",
              scope,
              prefs.goal,
              prefs.level,
              genre,
              epoch,
            ])}
            stop={stop}
            teacher={teacher}
          />
          <CoachBook14 key={"book" + scope} />
          <CoachNotebook
            data={data}
            genre={genre || prefs.genre || ""}
            previous={turns.at(-1)?.summary}
          />
        </div>
      )}

      <div hidden={focus} className="coachPanels">
        {!ear && (
          <div className="memoryBox">
            <CoachMemory
              prefs={prefs}
              openHistory={openHistory}
              resumeLoop={resumeLoop}
              change={(p) => {
                reset();
                setPrefs(p);
              }}
              forget={forget}
            />
          </div>
        )}
        {!ear && (
          <StudioReview
            key={"review-" + scope}
            genre={genre || prefs.genre}
            stop={stop}
            history={prefs.submissions}
            add={(row) =>
              setPrefs((p) => ({ ...p, submissions: [row, ...p.submissions] }))
            }
          />
        )}
        {file && !knowledge && (
          <details className="calmDockDrawer" key={"meter" + scope}>
            <summary>Đo theo ô nhịp · tempo cố định</summary>
            <p>
              Điền đủ bốn ô khi hỏi theo ô nhịp. Khoảng ô 3 đến 5 bao gồm cả ô 5.
            </p>
            <div className="tools">
              {(["tempo", "beats", "beat_unit", "first_beat"] as const).map(
                (key, i) => (
                  <label key={key}>
                    {
                      [
                        "BPM nốt đen",
                        "Tử số nhịp",
                        "Mẫu số nhịp",
                        "Đầu ô 1 (giây)",
                      ][i]
                    }
                    <input
                      type="number"
                      step={i === 0 || i === 3 ? "any" : 1}
                      min={i === 3 ? 0 : 1}
                      value={meter[key]}
                      onChange={(e) => {
                        reset();
                        setMeter({ ...meter, [key]: e.target.value });
                      }}
                    />
                  </label>
                ),
              )}
            </div>
          </details>
        )}
      </div>

      {!ear && !focus && (
        <div className="studyPlan">
          {turns.length > 0 && (
            <details className="calmDockDrawer">
              <summary>Lịch sử phiên · {turns.length}</summary>
              {turns.map((t, i) => (
                <div key={i}>
                  <b>{t.question}</b>
                  <p>{t.summary}</p>
                </div>
              ))}
            </details>
          )}
          {prefs.submissions.length > 0 && (
            <ReviewBook
              key={scope}
              entries={prefs.submissions}
              lessons={lessons}
              update={(submissions) =>
                setPrefs((p) => ({ ...p, submissions }))
              }
              plan={(reviewText) =>
                setPrefs((p) => ({ ...p, review: reviewText }))
              }
            />
          )}
          {stats.length > 0 && (
            <details className="calmDockDrawer">
              <summary>Lịch ôn · {stats.length} kỹ năng</summary>
              <p>
                Tối đa 32 lượt gần nhất. Mỗi ngày lấy lần tự đánh giá cuối cùng
                để so sánh. Lưu hồ sơ để xem lại sau.
              </p>
              {stats.map((s) => (
                <div className="scheduledLesson" key={s.name}>
                  <p>
                    {s.label} · cần tập lại {s.repeat}/{s.count} lần · ôn{" "}
                    {new Date(s.due).toLocaleDateString("vi-VN")}
                  </p>
                  {s.days.length > 1 && (
                    <PracticeComparison key={scope} item={s} />
                  )}
                  {s.topic && (
                    <button
                      type="button"
                      disabled={busy}
                      aria-label={"Ôn ngay · " + s.label}
                      onClick={() => {
                        reset();
                        review(s.topic);
                      }}
                    >
                      Ôn ngay
                    </button>
                  )}
                </div>
              ))}
              <button
                type="button"
                onClick={() => {
                  review(undefined);
                  setPrefs({ ...prefs, attempts: [] });
                }}
              >
                Xóa lịch ôn trong phiên
              </button>
            </details>
          )}
        </div>
      )}
    </div>
  );
}
