import type { RefObject } from "react";
import { Link } from "react-router-dom";
import { Teaching, Receipt, EvidenceDetails } from "./CloudCoach";
import { CoachPlayer } from "./CoachPlayer";
import { ListeningComparison } from "./ListeningComparison";
import { Tutor } from "./Teacher15";
import type { Prefs } from "./CoachMemory";
import type { Advice, CoachQuestion } from "./models";
import { practiceGuide } from "./practiceGuide";
import { sourceLabel } from "./sourceLabel";

function additionalNote(answer: Advice, note: string) {
  if ((answer.next_action + " " + answer.verify).includes(note)) return "";
  if (answer.scope !== "knowledge" || answer.sources?.length !== 1) return note;
  let rest = note.trim();
  for (const line of [answer.explanation, answer.next_action]) {
    if (!line || !/[.!?]$/.test(line)) continue;
    if (rest === line) return "";
    if (rest.startsWith(line + " ")) rest = rest.slice(line.length).trim();
    if (rest.endsWith(" " + line)) rest = rest.slice(0, -line.length).trim();
  }
  return rest;
}

function sourceCoverage(answer: Advice, id: string) {
  if (answer.scope !== "knowledge" || answer.sources?.length !== 1) return;
  const linked = answer.claims?.filter(
    (claim) => claim.evidence.length === 1 && claim.evidence[0] === id,
  );
  const explained = linked?.some(
    (c) => c.kind === "explanation" && c.text === answer.explanation,
  );
  const verified =
    practiceGuide(answer) ||
    linked?.some((c) => c.kind === "verification" && c.text === answer.verify);
  if (explained && verified) return "Giải thích và cách kiểm tra";
  if (explained) return "Giải thích";
  if (verified) return "Cách kiểm tra";
}

function extractParamHint(text: string): string | null {
  const m = text.match(
    /(?:[+-]?\d+(?:[.,]\d+)?\s*(?:dB|LUFS|dBFS|dBTP|Hz|kHz|ms|%)(?:\s*@\s*\d+(?:[.,]\d+)?\s*(?:Hz|kHz))?)/i,
  );
  return m ? m[0] : null;
}

function StudyLink({ source }: { source?: string }) {
  const next: Record<string, [string, string]> = {
    "rb-voicing": ["rnb", "Dẫn bè R&B"],
    "fl-velocity": ["trap", "Hi-hat Trap · tách lực và nhịp"],
    "fl-swing-mix": ["trap", "Hi-hat Trap · giữ độ nhún"],
    "pop-verse": ["pop", "Pop · mốc vào hook"],
  };
  const path = source && next[source];
  return path ? (
    <Link className="studyLink" to={"/learn/song?style=" + path[0]}>
      Thử 4 ô · {path[1]} →
    </Link>
  ) : null;
}

export type ComparisonStep = {
  source: NonNullable<Advice["sources"]>[number];
  explanation?: string;
  action?: string;
  check?: string;
};

type Props = {
  responsePanel: RefObject<HTMLElement | null>;
  answer: Advice;
  blind: boolean;
  busy: boolean;
  cloud: boolean;
  teacher: boolean;
  ear: boolean;
  daw: NonNullable<CoachQuestion["daw"]>;
  prefs: Prefs;
  question: string;
  rated: boolean;
  skill?: string;
  version?: File;
  comparison?: ComparisonStep[];
  reflection?: string;
  guide?: ReturnType<typeof practiceGuide>;
  chatTicket: RefObject<string | null>;
  submit: (
    b?: File,
    shortcut?: string,
    card?: undefined,
    editor?: "FL Studio" | "Audacity" | "Ableton Live",
  ) => Promise<void>;
  setBlind: (v: boolean) => void;
  setPrefs: (next: Prefs | ((p: Prefs) => Prefs)) => void;
  setSelection: (v: undefined) => void;
  reset: (keepPlayer?: boolean, keepChat?: boolean) => void;
  ask: (q: string) => void;
  say: (msg: string) => void;
  record: (repeat: boolean) => void;
  stop?: () => void;
};

export function MixCoachResponse({
  responsePanel,
  answer,
  blind,
  busy,
  cloud,
  teacher,
  ear,
  daw,
  prefs,
  question,
  rated,
  skill,
  version,
  comparison,
  reflection,
  guide,
  chatTicket,
  submit,
  setBlind,
  setPrefs,
  setSelection,
  reset,
  ask,
  say,
  record,
  stop,
}: Props) {
  const primaryText = blind
    ? "Nghe lần lượt A, B và X. Chọn mẫu giống X trước khi xem lời giải."
    : answer.style_focus
      ? answer.mix_prompt
      : answer.next_action;
  const paramBadge = primaryText ? extractParamHint(primaryText) : null;
  const topObservations = (answer.observations ?? []).slice(0, 4);

  return (
    <article
      ref={responsePanel}
      className={"auroraCoachReply calmCoachReply" + (blind ? " isBlind" : "")}
      style={{ scrollMarginTop: 76 }}
    >
      <div className="coachMetaBar">
        <span
          className={
            "coachScopePill " +
            (blind
              ? "blind"
              : (answer.observations ?? []).length > 0
                ? "measured"
                : answer.scope === "missing"
                  ? "missing"
                  : "guided")
          }
          aria-hidden="true"
        >
          <i className="scopeDot" />
          {blind
            ? "CHẾ ĐỘ NGHE MÙ"
            : (answer.observations ?? []).length > 0
              ? "ĐO TRỰC TIẾP TRÊN TỆP"
              : answer.scope === "missing"
                ? "CẦN THÊM DỮ KIỆN"
                : "HƯỚNG DẪN SƯ PHẠM"}
        </span>
        <small className="coachModeRightPill">
          {answer.mode} {answer.model_id}
          {answer.requested_model && (
            <small>
              {" "}
              · Đã chọn {answer.requested_model} · {answer.placement}
              {answer.fallback &&
                !answer.demo_seconds &&
                " · Kiểm tra ollama list, chọn model đã cài hoặc tắt Ollama."}
            </small>
          )}
        </small>
      </div>

      {!blind && !!answer.conversation?.pending?.length && (
        <p className="calmPendingRow">
          Còn lại ·{" "}
          {answer.conversation.pending
            .map(
              (t) =>
                ({
                  vocal: "độ rõ lời hát",
                  bass: "kick và bass",
                  timing: "độ nhún",
                  section: "chênh lệch giữa các đoạn",
                })[t],
            )
            .join(" · ")}{" "}
          <button
            type="button"
            disabled={busy}
            onClick={() => void submit(undefined, "Còn phần kia thì sao?")}
          >
            Tiếp tục ý sau
          </button>
        </p>
      )}

      {!blind && answer.lesson11 && <Teaching lesson={answer.lesson11} />}
      {prefs.goal && <p className="calmGoalLine">Mục tiêu · {prefs.goal}</p>}

      {answer.lesson11 ? (
        <details>
          <summary>Hướng dẫn tại máy</summary>
          {answer.summary}
        </details>
      ) : (
        <h3 className="calmReplySummary">{answer.summary}</h3>
      )}

      {answer.first_song && (
        <Link
          className="calmInlineLink"
          to={"/learn/song" + (answer.song_style ? "?style=" + answer.song_style : "")}
        >
          Làm bài nhạc đầu tiên →
        </Link>
      )}

      {answer.lesson11 ? null : comparison ? (
        <div
          className="coachComparison calmActionCards"
          aria-label="So sánh từng công cụ"
          role="group"
        >
          {comparison.map(({ source, explanation, action, check }, idx) => (
            <div key={source.id} className="calmPriorityItem">
              <div className="calmPriorityHead">
                <span className="calmPriorityBadge">0{idx + 1}</span>
                <h4>
                  <a href={source.url} target="_blank" rel="noreferrer">
                    {source.title} ↗
                  </a>
                </h4>
              </div>
              <p className="firstAction">{action}</p>
              <small className="calmCheckHint">Kiểm tra: {check}</small>
              <details className="calmInlineExpand">
                <summary>Xem giải thích</summary>
                <p>{explanation}</p>
              </details>
            </div>
          ))}
        </div>
      ) : (
        <div className="calmActionCards">
          {primaryText && (
            <div className="calmPriorityItem isPrimary">
              <div className="calmPriorityHead">
                <span className="calmPriorityBadge isGold">
                  01 · {daw === "other" ? "DAW" : daw}
                </span>
                {paramBadge && <code className="calmParamPill">{paramBadge}</code>}
                {!blind &&
                  answer.scope !== "missing" &&
                  daw === "FL Studio" &&
                  /\b(?:F[4-9]|Ctrl\+[ADCVX])\b/i.test(answer.next_action) && (
                    <span className="flKeycapsCol" aria-hidden="true">
                      {[
                        ...new Set(
                          answer.next_action.match(/\b(?:F[4-9]|Ctrl\+[ADCVX])\b/gi),
                        ),
                      ].map((key) => (
                        <kbd key={key}>{key}</kbd>
                      ))}
                    </span>
                  )}
              </div>
              <p className="firstAction">{primaryText}</p>
            </div>
          )}

          {!answer.lesson11 && !comparison && answer.verify && (
            <div className="calmPriorityItem">
              <div className="calmPriorityHead">
                <span className="calmPriorityBadge">02 · KIỂM TRA TAI</span>
              </div>
              {answer.symbol && !answer.demo_seconds && (
                <small>Tự kiểm tra với bài tập gốc trong DAW</small>
              )}
              <p>{answer.verify}</p>
            </div>
          )}

          {topObservations.length > 0 && (
            <div className="calmPriorityItem">
              <div className="calmPriorityHead">
                <span className="calmPriorityBadge">03 · ĐIỂM ĐO CHÍNH</span>
              </div>
              <ul className="calmObsBullets">
                {topObservations.map((o) => {
                  const base = o.id.startsWith("B.")
                    ? (answer.observations ?? []).find(
                        (a) => a.id === "A." + o.id.slice(2),
                      )
                    : undefined;
                  return (
                    <li key={o.id}>
                      <span>{o.metric}</span>
                      <code className="studioMono">
                        {o.value == null
                          ? "—"
                          : Number(o.value.toFixed(2)) + " " + o.unit}
                        {base?.value != null && o.value != null
                          ? ` (Δ ${(o.value - base.value).toFixed(2)})`
                          : ""}
                      </code>
                    </li>
                  );
                })}
              </ul>
            </div>
          )}

          {teacher && !blind && (
            <Tutor
              key={answer.teacher15?.id ?? "none"}
              ticket={answer.teacher15}
              chat={chatTicket}
            />
          )}

          {answer.explanation && (
            <div className="atelierEvidenceBox">
              <small className="evidenceEyebrow" aria-hidden="true">
                {answer.observations?.length
                  ? "BẰNG CHỨNG ĐO & GIỚI HẠN ÂM HỌC"
                  : "GIẢI THÍCH"}
              </small>
              <p>{answer.explanation}</p>
              {!!(answer.limitations ?? []).length && (
                <small className="evidenceLimitPreview" aria-hidden="true">
                  Giới hạn: {answer.limitations![0]}
                </small>
              )}
            </div>
          )}
        </div>
      )}

      {(answer.listen_window ?? []).length > 0 && (
        <b className="calmListenMarker studioMono">
          Nghe tại mốc ·{" "}
          {(answer.listen_window ?? []).map((n) => n.toFixed(3)).join("–")} s
        </b>
      )}

      {answer.conversation?.subject === "compose" &&
        answer.conversation.composition && (
          <div className="tools">
            <strong>
              {answer.conversation.composition.key}
              {answer.conversation.composition.mode === "major" ? " trưởng" : "m"}{" "}
              · {answer.conversation.composition.tempo} BPM ·{" "}
              {answer.conversation.composition.bars} ô
            </strong>
            {!!answer.preview_revision && !blind && (
              <>
                <button
                  disabled={busy}
                  type="button"
                  onClick={() => void submit(undefined, "Áp dụng bản thử")}
                >
                  Áp dụng bản thử
                </button>
                <button
                  disabled={busy}
                  type="button"
                  onClick={() => void submit(undefined, "Giữ bản hiện tại")}
                >
                  Bỏ bản thử
                </button>
              </>
            )}
            {!answer.preview_revision && (
              <button
                type="button"
                onClick={() => {
                  setPrefs((p) => ({
                    ...p,
                    loop: answer.conversation?.composition ?? undefined,
                  }));
                  say(
                    "Đã thêm vòng vào bản nháp. Bấm Lưu mục tiêu và bài ôn trong Ghi nhớ trên máy để giữ cho buổi sau.",
                  );
                }}
              >
                Thêm vòng vào bản nháp
              </button>
            )}
            {answer.conversation.undo && (
              <button
                type="button"
                onClick={() => void submit(undefined, "Hoàn tác")}
              >
                Hoàn tác thay đổi
              </button>
            )}
            {!blind &&
              answer.clips?.map(
                (clip, i) =>
                  clip.midi &&
                  clip.revision ===
                    (answer.preview_revision ||
                      answer.conversation?.revision) && (
                    <a
                      key={clip.name}
                      download={`loop-${i ? "B" : "A"}.mid`}
                      href={`data:audio/midi;base64,${clip.midi}`}
                    >
                      Tải MIDI {i ? "B" : "A"} · {clip.harmony?.length} ô
                    </a>
                  ),
              )}
          </div>
        )}

      {answer.conversation?.subject === "compose" &&
        answer.conversation.composition?.style &&
        answer.conversation.composition.bars >= 2 && (
          <div
            className="tools styleLessons"
            role="group"
            aria-label="Chọn cách nghe"
          >
            <strong>
              {answer.style_focus ? "Nghe cách phối" : "Nghe hòa âm"}
            </strong>
            <button
              type="button"
              onClick={() => void submit(undefined, "Nghe thử")}
            >
              Nghe hòa âm
            </button>
            {(answer.conversation.composition.style === "Trap"
              ? ["Cụm hi-hat", "Nhấn nhẹ", "Khoảng trống"]
              : ["Modern Pop", "Pop Ballad"].includes(
                    answer.conversation.composition.style,
                  )
                ? ["Điểm vào hook", "Đón phách", "Chừa chỗ"]
                : ["Xếp bè", "Nốt màu", "Rải hợp âm"]
            ).map((name, i) => (
              <button
                type="button"
                key={name}
                aria-pressed={answer.style_focus === i + 1}
                onClick={() =>
                  void submit(undefined, "Nghe cách phối " + (i + 1))
                }
              >
                {name}
              </button>
            ))}
            {!!answer.style_focus && (
              <button
                type="button"
                onClick={() =>
                  void submit(
                    undefined,
                    "Nghe cách phối " +
                      answer.style_focus +
                      (answer.style_solo ? "" : " riêng"),
                  )
                }
              >
                {answer.style_solo
                  ? "Trở lại bản phối"
                  : "Nghe riêng lớp đang học"}
              </button>
            )}
          </div>
        )}

      {answer.mix_prompt && !answer.demo_seconds && (
        <div className="tools">
          <button
            type="button"
            onClick={() => void submit(undefined, "Nghe ví dụ A/B")}
          >
            Nghe ví dụ A/B
          </button>
          <small>Hai mẫu âm tổng hợp trên máy · Không cần plugin</small>
        </div>
      )}

      {answer.demo_seconds && (
        <b>
          {answer.mix_prompt
            ? "So sánh hai âm tổng hợp"
            : answer.clips?.[0]?.grid
              ? "Nghe và gõ theo"
              : answer.clips?.[0]?.score
                ? "Nghe từng bè"
                : "Âm minh họa từ ký hiệu"}
          {" · "}
          {Number(answer.demo_seconds?.toFixed(2))} giây mỗi lượt
        </b>
      )}

      {answer.mix_prompt &&
      answer.demo_seconds &&
      answer.clips?.length === 2 ? (
        <ListeningComparison
          key={[
            answer.topic,
            answer.symbol,
            answer.preview_revision,
            answer.conversation?.revision,
            answer.style_focus,
            answer.style_solo,
          ].join("/")}
          prompt={
            answer.style_focus
              ? "Chuyển A/B tại cùng vị trí. Tự mô tả điểm khác trước khi xem cách làm."
              : answer.mix_prompt
          }
          onBlind={setBlind}
          revealText={answer.style_focus ? answer.next_action : undefined}
          clips={answer.clips}
          range={[0, answer.demo_seconds]}
          stop={stop}
          say={say}
        />
      ) : (
        !!answer.clips?.length && (
          <CoachPlayer
            key={answer.conversation?.revision}
            clips={answer.clips}
            range={
              answer.demo_seconds
                ? [0, answer.demo_seconds]
                : (answer.listen_window ?? [])
            }
            stop={stop}
            say={say}
          />
        )
      )}

      {!!(answer.observations ?? []).length && (
        <details
          open={(answer.observations ?? []).some((o) => o.id.startsWith("B."))}
        >
          <summary>Vì sao? · Số đo trên tệp</summary>
          {(answer.observations ?? []).map((o) => {
            const base = o.id.startsWith("B.")
              ? (answer.observations ?? []).find(
                  (a) => a.id === "A." + o.id.slice(2),
                )
              : undefined;
            return (
              <p key={o.id}>
                {o.metric} ·{" "}
                <b>
                  {o.value == null
                    ? "Không xác định"
                    : Number(o.value.toFixed(5)) + " " + o.unit}
                </b>{" "}
                {base?.value != null && o.value != null
                  ? " Δ " +
                    (o.value - base.value).toFixed(5) +
                    " " +
                    (o.unit === "%" ? "điểm %" : o.unit)
                  : ""}{" "}
                · {o.start.toFixed(3)}–{o.end.toFixed(3)} s
              </p>
            );
          })}
        </details>
      )}

      {!ear && answer.scope === "missing" && !!answer.choices?.length && (
        <div
          className="tools"
          role="group"
          aria-label={
            answer.topic === "choose-editor"
              ? "Chọn phần mềm cho câu này"
              : answer.topic === "transfer-fl"
                ? "Chọn nội dung muốn chuyển từ FL Studio"
                : ["choose-editor-fl", "choose-trim", "export-help"].includes(
                      answer.topic ?? "",
                    )
                  ? "Chọn thao tác cần làm"
                  : answer.choices.length === 1
                    ? "Chọn bài theo công cụ"
                    : "Chọn nội dung cần ghi"
          }
        >
          {answer.choices.map((choice) => (
            <button
              key={choice}
              type="button"
              onClick={() => {
                if (answer.topic !== "choose-editor")
                  return void submit(undefined, choice);
                if (
                  choice === "FL Studio" ||
                  choice === "Audacity" ||
                  choice === "Ableton Live"
                )
                  void submit(undefined, question, undefined, choice);
              }}
            >
              {choice}
            </button>
          ))}
        </div>
      )}

      {!!answer.style_focus && !blind && (
        <details>
          <summary>Đối chiếu với Piano roll sau khi nghe</summary>
          <p>{answer.next_action}</p>
        </details>
      )}

      {!ear && skill && answer.scope !== "missing" && (
        <div className="tools calmFollowChips">
          {[
            "Giải thích đơn giản hơn",
            "Tại sao lại như vậy?",
            "Ngày mai em nên học gì?",
          ].map((x) => (
            <button
              type="button"
              key={x}
              onClick={() => {
                reset();
                setSelection(undefined);
                ask(x);
              }}
            >
              {x}
            </button>
          ))}
        </div>
      )}

      {!blind && answer.cloud && <Receipt audit={answer.cloud} />}
      {!blind &&
        answer.cloud?.status === "fallback" &&
        !version &&
        ["busy", "timeout", "network", "http_429", "http_503"].includes(
          answer.cloud.reason ?? "",
        ) && (
          <button type="button" disabled={busy} onClick={() => void submit()}>
            Thử lại · có thể tính phí
          </button>
        )}

      {!blind && !!answer.trace12?.length && (
        <EvidenceDetails
          steps={answer.trace12}
          sources={answer.sources}
          limit={answer.limitations?.[0]}
          check={answer.verify}
        />
      )}

      {!answer.cloud && answer.inference && (
        <details className="inference">
          <summary>
            {
              {
                off: "Ollama tắt",
                rules: "Đã dùng quy tắc",
                ask: "Cần hỏi lại",
                applied: "AI đã hỗ trợ",
                fallback: "Đã quay về ngoại tuyến",
              }[answer.inference.status ?? "off"]
            }
          </summary>
          <small>
            {answer.inference.calls} lần suy luận · {answer.inference.elapsed_ms}{" "}
            ms · {answer.inference.input_tokens} token vào ·{" "}
            {answer.inference.output_tokens} token ra
          </small>
          <p>
            {answer.inference.received} {answer.inference.device} ·{" "}
            {answer.inference.applied_field || answer.inference.reason}
          </p>
          <code style={{ overflowWrap: "anywhere" }}>
            {answer.inference.request_id} {answer.inference.digest}
          </code>
        </details>
      )}

      <div className="calmMetaFoot">
        {!answer.cloud && !cloud && !teacher && <small>Gemini tắt · </small>}
        {answer.retrieval && (
          <small>
            Tra cứu trên máy ·{" "}
            {answer.retrieval === "Agent 12"
              ? "kiểm tra và tìm bổ sung"
              : answer.retrieval === "Graph 12"
                ? "liên kết bài học"
                : answer.retrieval}
          </small>
        )}
      </div>

      {answer.fallback && <p role="status">{answer.fallback}</p>}
      {!blind && !answer.first_song && answer.scope === "knowledge" && (
        <StudyLink source={answer.sources?.[0]?.id.split(":")[0]} />
      )}
      {!blind && answer.practice13 && (
        <Link to={"/learn/self/" + answer.practice13.id}>
          Tự luyện · {answer.practice13.goal}
        </Link>
      )}
      {reflection && (
        <p className="coachFollowUp">
          <strong>{reflection}</strong>
        </p>
      )}

      {!blind && answer.practice && (
        <details>
          <summary>Bài tập và lịch ôn</summary>
          {guide ? (
            <dl className="practiceGuide">
              <dt>Thử trong DAW</dt>
              <dd>{guide.task}</dd>
              <dt>Tự kiểm tra</dt>
              <dd>{guide.check}</dd>
              {guide.mistake && (
                <>
                  <dt className="exerciseWarning">Lỗi dễ gặp</dt>
                  <dd>{guide.mistake}</dd>
                </>
              )}
            </dl>
          ) : (
            <p>
              {answer.scope === "knowledge" &&
              answer.next_action.includes(answer.practice)
                ? "Thử lại trên một đoạn khác. Trước khi làm, dự đoán điều sẽ thay đổi rồi so với kết quả."
                : answer.practice}
            </p>
          )}
          <button
            onClick={() => {
              const date = new Date();
              date.setDate(date.getDate() + 1);
              setPrefs({
                ...prefs,
                review: (
                  date.toLocaleDateString("vi-VN") +
                  " · " +
                  (answer.scope === "knowledge" &&
                  answer.practice &&
                  !answer.verify.includes(answer.practice)
                    ? (guide?.task ?? answer.practice)
                    : answer.next_action)
                ).slice(0, 220),
              });
              say("Đã điền bài ôn. Mở Ghi nhớ trên máy để lưu.");
            }}
          >
            Hẹn ôn ngày mai
          </button>
        </details>
      )}

      {!ear && skill && answer.scope !== "missing" && (
        <details>
          <summary>Tự đánh giá sau khi luyện</summary>
          <p>Chọn sau khi nghe lại. Mỗi lượt chỉ ghi một lần, không cấp XP.</p>
          <div className="tools">
            <button disabled={rated} onClick={() => record(true)}>
              Cần tập lại
            </button>
            <button disabled={rated} onClick={() => record(false)}>
              Đã tự kiểm tra
            </button>
          </div>
          {rated && <small>Đã ghi vào lịch ôn trong phiên.</small>}
        </details>
      )}

      {(answer.missing_inputs ?? [])
        .filter((m) => m !== answer.next_action)
        .map((m) => (
          <p key={m}>{m}</p>
        ))}

      <details open className="calmSourcesDetails">
        <summary>Nguồn và giới hạn</summary>
        {(answer.limitations ?? []).map((l) => (
          <p key={l}>{l}</p>
        ))}
        {(answer.sources ?? []).map((s) => {
          const coverage = sourceCoverage(answer, s.id);
          const note = additionalNote(answer, s.note);
          return (
            <p key={s.id}>
              {coverage && (
                <small className="sourceCoverage">{coverage}</small>
              )}
              <a href={s.url} target="_blank" rel="noreferrer">
                {sourceLabel(s)}
              </a>
              {s.revision && (
                <small className="sourceRevision">
                  {s.applicability} · Bản mục {s.revision} ·{" "}
                  {s.checked ? "Ghi nhận " + s.checked : "Thiếu ngày kiểm"}
                </small>
              )}
              {note && (
                <span className="sourceNote">
                  {answer.topic?.startsWith("ref-minor-") &&
                    "Ví dụ gốc trong bài học · "}
                  {answer.topic?.startsWith("ref-beats-") &&
                    "Thử thêm với cặp tần số khác · "}
                  {note}
                </span>
              )}
            </p>
          );
        })}
      </details>

      {answer.lesson_id && (
        <Link className="calmInlineLink" to={"/learn/" + answer.lesson_id}>
          Mở bài liên quan →
        </Link>
      )}
    </article>
  );
}
