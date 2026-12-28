import {TeacherControls,Tutor,stopDaily,studyHeader,closeChat} from "./Teacher15";
import {inCheck} from "./ClapCheck";
import {useProvider,action,Teaching,Receipt,EvidenceDetails} from "./CloudCoach";
import { useLayoutEffect, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { CoachBook14 } from "./PracticeMemory";
import { Inspection14 } from "./Inspection14";
import { CoachPlayer } from "./CoachPlayer";
import { ListeningComparison } from "./ListeningComparison";
import { CoachMemory, blank, type Prefs } from "./CoachMemory";
import { examplePrompt, savedNinth } from "./reviewExample";
import { RecallPanel, PracticeComparison } from "./RecallPanel";
import { progressSummary, reviewSchedule } from "./reviewSchedule";
import { reviewRecall } from "./submissionMetrics";
import { ReviewBook } from "./ReviewBook";
import {CoachNotebook} from "./CoachNotebook";
import type { Advice, Analysis, CoachQuestion, Lesson, StudyCard } from "./models";
import { Workshops, usePublishedLabs } from "./Workshops";
import { StudyShelf } from "./StudyShelf";
import { StudioReview } from "./StudioReview";
import { practiceGuide, reviewTitle } from "./practiceGuide";
import { sourceLabel } from "./sourceLabel";
import "./mix.css";

type ReviewCard = StudyCard & { chapter?: string; symbol?: string };

const flStarters = [
  ["Phát cả bài", "Vì sao bấm Play mà chỉ nghe một Pattern?"],
  ["Gõ nhịp đặt BPM", "Làm sao gõ theo ý tưởng để đặt BPM trong FL?"],
  ["Hiện nốt mờ", "Làm sao hiện nốt kênh khác trong Piano roll?"],
  ["Tạo nhấn hi-hat", "Đổi lực hi-hat có tạo điểm nhấn khi giữ nguyên lưới?"],
] as const;

// Only send known editor names. Legacy free-text preferences stay on this device.
function mainDaw(value: string): NonNullable<CoachQuestion["daw"]> {
  const label = value.trim().toLowerCase();
  if (!label || /^(?:fl(?:\s*studio)?|fruity loops)(?:\s*\d[\d.]*)?(?: (?:producer|signature|fruity|all plugins) edition)?$/.test(label))
    return "FL Studio";
  if (/^(?:ableton(?: live)?|live)(?:\s*\d[\d.]*)?$/.test(label)) return "Ableton Live";
  return label === "audacity" ? "Audacity" : "other";
}

function additionalNote(answer: Advice, note: string) {
  if ((answer.next_action + " " + answer.verify).includes(note)) return "";
  if (answer.scope !== "knowledge" || answer.sources?.length !== 1) return note;
  // Retain the source wording and punctuation of any detail not already on screen.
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
  const explained = linked?.some((c) => c.kind === "explanation" && c.text === answer.explanation);
  const verified = practiceGuide(answer) || linked?.some(
    (c) => c.kind === "verification" && c.text === answer.verify,
  );
  if (explained && verified) return "Giải thích và cách kiểm tra";
  if (explained) return "Giải thích";
  if (verified) return "Cách kiểm tra";
}

function comparisonSteps(answer: Advice) {
  if (answer.scope !== "knowledge" || answer.sources?.length !== 2) return;
  const steps = answer.sources.map((source) => {
    const linked = answer.claims?.filter(
      (c) => c.evidence.length === 1 && c.evidence[0] === source.id,
    );
    const explanation = linked?.find((c) => c.kind === "explanation")?.text;
    const prefix = source.title + " · ";
    return {
      source,
      explanation: explanation?.startsWith(prefix)
        ? explanation.slice(prefix.length)
        : explanation,
      action: linked?.find((c) => c.kind === "procedure")?.text,
      check: linked?.find((c) => c.kind === "verification")?.text,
    };
  });
  if (steps.every((s) => s.explanation && s.action && s.check)) return steps;
}

export function MixCoach({
  file,
  data,
  stop,
  epoch = 0,
  clearAttachment,
  ear = false,
  lessons = [],
  openHistory = false,
}: {
  file?: File;
  data?: Analysis;
  stop?: () => void;
  epoch?: number;
  clearAttachment?: () => void;
  ear?: boolean;
  lessons?: Lesson[];
  openHistory?: boolean;
}) {
  const initialQuestion = ear
    ? "Cách nghe EQ trong bài này?"
    : "Sao gộp mono lại mất tiếng?";
  const [question, ask] = useState(initialQuestion);
  const [turns, setTurns] = useState<{ question: string; summary: string }[]>(
    [],
  );
  const [focus, setFocus] = useState(false);
  const [genre, style] = useState("");
  const [blind,setBlind]=useState(false);
  const [answer, show] = useState<Advice>();
  const [status, say] = useState("");
  const [busy, wait] = useState(false);
  const responsePanel = useRef<HTMLElement>(null);
  const notice = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    if (ear) return;
    const node = answer ? responsePanel.current : !busy && status ? notice.current : null;
    if (!node) return;
    const rect = node.getBoundingClientRect();
    const bottom = node.querySelector(".firstAction")?.getBoundingClientRect().bottom ?? rect.bottom;
    if (rect.top < 68 || bottom > window.innerHeight - 12)
      node.scrollIntoView({block:"start", behavior:"instant"});
  }, [answer, busy, ear, status]);

  const [rerank, rank] = useState(false);
  const [model,chooseModel]=useState<NonNullable<CoachQuestion["model"]>>("qwen2.5:0.5b");
  const [device,place]=useState<NonNullable<CoachQuestion["device"]>>("cpu");
  const settings=useProvider();
  const [override, enable] = useState<boolean>();
  const local=override ?? (!ear && settings?.provider==="ollama");
  const [teacher,setTeacher]=useState(false);
  const [manual,selectManual]=useState(false);
  const cloud=!manual && !teacher && !ear && !local && settings?.provider==="gemini";
  const [version, choose] = useState<File>();
  const [expanded, expand] = useState(false);
  const [aligned, confirm] = useState(false);
  const bInput = useRef<HTMLInputElement>(null);
  const previewPrompt = useRef("");
  const pending = useRef<AbortController | null>(null);
  const [prefs, setPrefs] = useState<Prefs>(blank);
  const [reviewKey, review] = useState<string>();
  const [editingDaw, setEditingDaw] = useState(false);
  const daw = editingDaw ? "other" : mainDaw(prefs.daw);
  const [knowledge, readOnly] = useState(false);
  const [selection, setSelection] = useState<ReviewCard>();
  // The composer owns the active chat ticket while typing hides the tutor panel.
  const chatTicket=useRef<string|null>(null);
  const session = useRef<{ previous: string; marker: number[]; symbol?: string; conversation?: CoachQuestion["conversation"] }>({
    previous: "",
    marker: [],
  });
  const [scope, advance] = useState(0);
  const [meter, setMeter] = useState({
    tempo: "",
    beats: "",
    beat_unit: "",
    first_beat: "",
  });
  function clearTurn() {
    setSelection(undefined);
    setTurns([]);
    setFocus(false);
    removeB();
    expand(false);
    session.current = { previous: "", marker: [] };
    setMeter({ tempo: "", beats: "", beat_unit: "", first_beat: "" });
  }
  useLayoutEffect(clearTurn, [epoch]);
  function forget() {
    advance((n) => n + 1);
    clearAttachment?.();
    clearTurn();
    setTeacher(false);
    setEditingDaw(false);
    setPrefs(blank);
    style("");
    ask(initialQuestion);
  }
  function removeB() {
    reset();
    if (bInput.current) bInput.current.value = "";
    choose(undefined);
    confirm(false);
  }
  function reset(keepPlayer = false, writing = false) {
    if(!writing)closeChat(chatTicket);
    review(undefined);
    pending.current?.abort();
    pending.current = null;
    if (!keepPlayer) window.dispatchEvent(new Event("stopcoach"));
    wait(false);
    say("");
    if (keepPlayer) return;
    setBlind(false);
    show(undefined);
  }
  useEffect(() => {
    return () => {
      closeChat(chatTicket);
      pending.current?.abort();
    };
  }, []);
  function recall() {
    const q = question
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replaceAll("đ", "d");
    if (!ear && !file && stats.length &&
        /\b(?:tu danh gia|lich on|bai tu on)\b/.test(q) &&
        /\b(?:tien bo|tien trien|thay doi|so sanh|so voi|ket qua|tinh hinh)\b/.test(q) &&
        !/\d|\b(?:mono|lufs|tep|file|ban thu|midi|giay|bai nop|dap an|bo qua)\b/.test(q)) {
      const recent = stats.reduce((a, b) => b.days[0].date > a.days[0].date ? b : a);
      const summary = "Kỹ năng vừa luyện · " + progressSummary(recent);
      say(summary);
      if (recent.topic) review(recent.topic);
      setTurns((t) => [...t.slice(-11), { question, summary }]);
      return true;
    }
    if (!ear && !file) {
      const summary = reviewRecall(q, prefs.submissions, lessons);
      if (summary) {
        say(summary);
        setTurns((t) => [...t.slice(-11), { question, summary }]);
        return true;
      }
    }
    if (
      ear ||
      /\d|\b(midi|tap tin|mono|tep|stereo|bass|lufs|peak|thu am|vocal|beat|dap an)\b/.test(
        q,
      )
    )
      return false;
    // "Lời" (lyrics) and "lỗi" (mistake) collapse to the same spelling.
    // Ignore lyric phrases only for recall, keeping the original prompt intact.
    const recallTerms = q.replace(
      /\b(?:(?:viet|dat|sua|phan|cau|chen) loi|loi (?:bai hat|hat|nhac|verse|bridge|hook|chorus|rap))\b/g,
      " ",
    );
    const repeated =
      /\b(loi|sai|mac|yeu)\b/.test(recallTerms) &&
      /\b(nhieu nhat|thuong|lap lai|hay|nhieu lan)\b/.test(q);
    const next =
      /\b(ngay mai|tiep theo|hom sau)\b/.test(q) &&
      /\b(luyen|hoc|on)\b/.test(q);
    if (!repeated && !(next && stats.length)) return false;
    const frequent = stats
      .filter((s) => s.repeatDays >= 2)
      .sort((a, b) => b.repeatDays - a.repeatDays);
    const summary = repeated
      ? frequent.length
        ? "Bạn đã chọn cần tập lại vào nhiều ngày nhất ở " +
          frequent
            .filter((s) => s.repeatDays === frequent[0].repeatDays)
            .map((s) => s.label + " (" + s.repeatDays + "/" + s.days.length + " ngày)")
            .join(", ") +
          ". Đây là tự đánh giá. Hãy thử lại trên một đoạn khác."
        : "Chưa đủ lần tự đánh giá để nhận ra lỗi lặp lại. Hãy luyện cùng kỹ năng ở buổi khác rồi ghi lại kết quả."
      : "Theo lịch tự đánh giá, hãy ôn " +
        stats[0].label +
        " vào " +
        new Date(stats[0].due).toLocaleDateString("vi-VN") +
        ". Thử một đoạn mới rồi so với mục tiêu ban đầu.";
    say(summary);
    const planned = repeated ? frequent[0] : stats[0];
    if (planned?.topic) review(planned.topic);
    setTurns((t) => [...t.slice(-11), { question, summary }]);
    return true;
  }
  async function submit(b?: File, shortcut?: string, picked?: ReviewCard, editor?: CoachQuestion["editor_choice"]) {
    if (busy || pending.current) return;
    if(inCheck()){
      say("Hãy hoàn tất lượt tự kiểm clap hoặc mở hướng dẫn trước khi hỏi Coach.");
      return;
    }
    const keepPlayer = !!answer?.conversation?.composition && !!answer.clips?.length && !picked && !b && !shortcut;
    reset(keepPlayer,teacher&&!picked&&!shortcut&&!b);
    const card = picked ?? (!shortcut && !b && selection?.prompt === question ? selection : undefined);
    if (!card && !shortcut && !b && recall()) return;
    const prompt = card?.prompt ?? shortcut ?? question;
    const demo = shortcut === "Nghe ví dụ A/B" || !!card?.symbol;
    if (picked) {
      setSelection(picked);
      ask(prompt);
      readOnly(true);
      session.current = { previous: "", marker: [] };
    }
    if (shortcut && !demo) ask(prompt);
    const abort = new AbortController();
    pending.current = abort;
    wait(true);
    say(
      demo
        ? "Đang tạo hai mẫu âm trên máy"
        : (file && !card && !shortcut && !knowledge ? "Đang đo trên máy · " : "") +
            "Đang tìm nguồn" +
            (local ? " · Đang xử lý cục bộ" : cloud && !blind && !card && !shortcut ? " · Đang chuẩn bị lời giải thích" : ""),
    );
    const timer = setTimeout(() => {
      if (pending.current !== abort) return;
      abort.abort();
      wait(false);
      say("Quá thời gian. Thử lại ở chế độ ngoại tuyến.");
    }, 115000);
    try {
      const body = JSON.stringify({
        question: card?.symbol ? "Nghe ví dụ A/B" : card ? "ôn kiến thức" : prompt,
        apply_preview: shortcut === "Áp dụng bản thử" && answer?.preview_revision ?
          {revision: answer.preview_revision, prompt: previewPrompt.current} : undefined,
        goal: prefs.goal || prefs.longTerm,
        level: prefs.level,
        daw: ear ? "" : daw,
        editor_choice: editor,
        ...(card ? { previous: card.topic, symbol: card.symbol, marker: [] } : session.current),
        ...Object.fromEntries(
          Object.entries(meter)
            .filter(([, v]) => v !== "")
            .map(([k, v]) => [k, Number(v)]),
        ),
        genre: genre || prefs.genre,
        aligned: !!b && aligned,
        local: local && !demo, model, device, guided: true,
        cloud:cloud && !blind && !demo && !shortcut && !card ? action(settings) : undefined,
        rerank: !ear && rerank && !demo,
        context: ear ? "ear" : "studio",
      });
      let a = card || shortcut || (knowledge && !b) ? undefined : file;
      if (a) {
        const check = await fetch("/api/v1/coach-input", {
          method: "POST",
          signal: abort.signal,
          headers: { "x-classroom": "1", "content-type": "application/json" },
          body,
        });
        if (!check.ok) throw Error();
        if ((await check.json()) !== true) {
          if (b) {
            say("Hãy nêu phép đo cần đối chiếu, ví dụ mono hoặc đỉnh mẫu.");
            return;
          }
          a = undefined;
        }
      }
      const params = new URLSearchParams({ size: String(a?.size || 0) });
      if (data) {
        params.set("start", String(data.start));
        params.set("duration", String(data.duration));
      }
      const response = await fetch("/api/v1/mix-coach?" + params, {
        method: "POST",
        signal: abort.signal,
        headers: {
          "x-classroom": "1",
          ...(teacher&&!blind&&!demo&&!card&&!shortcut?studyHeader("chat"):{}),
          "x-question": encodeURIComponent(body),
        },
        body: new Blob([...(a ? [a] : []), ...(b ? [b] : [])]),
      });
      if (!response.ok) throw Error();
      const result: Advice = await response.json();
      if (
        typeof result?.summary !== "string" ||
        !Array.isArray(result.sources) ||
        !Array.isArray(result.observations) ||
        !Array.isArray(result.clips) ||
        result.sources.some((s) => !s.url.startsWith("https://"))
      )
        throw Error();
      if (!abort.signal.aborted && card?.chapter &&
          (result.topic !== card.topic || !result.clips.length ||
            (card.symbol ? result.symbol !== card.symbol || result.clips.length !== 2
              : result.review_topic !== card.chapter))) {
        say("Ví dụ này không còn khớp với bài học. Hãy chọn lại chương trong Tìm bài học.");
        setSelection(undefined);
        return;
      }
      if (!abort.signal.aborted) {
        if(result.routing==="restricted"){
          show(result);
          say("");
          return;
        }
        if (keepPlayer && result.keep_playing && answer?.conversation?.revision === result.conversation?.revision) {
          Object.assign(result, {clips: answer.clips, demo_seconds:answer.demo_seconds,
            preview_revision:answer.preview_revision, style_focus:answer.style_focus, style_solo:answer.style_solo});
        } else {
          if (keepPlayer) window.dispatchEvent(new Event("stopcoach"));
          previewPrompt.current = result.preview_revision ? prompt : "";
        }
        session.current = {
          previous: result.topic ?? "",
          symbol: result.symbol || undefined,
          conversation: result.conversation ?? undefined,
          marker: result.listen_window ?? [],
        };
        if (!ear)
          setTurns((t) => [
            ...t.slice(-11),
            { question: prompt, summary: result.summary },
          ]);
        setRated(false);
        setBlind(false);
        show(result);
        say("");
      }
    } catch {
      if (!abort.signal.aborted)
        say(
          "Chưa nhận được phản hồi. Kiểm tra kết nối cục bộ, tệp và đoạn đo rồi thử lại.",
        );
    } finally {
      clearTimeout(timer);
      if (pending.current === abort) { pending.current = null; wait(false); }
    }
  }
  const [rated, setRated] = useState(false);
  const skill = answer?.review_topic || answer?.topic;
  const comparison = answer && comparisonSteps(answer);
  // When the listening check is already visible, show only the follow-up.
  const reflection = answer?.verify && !comparison && !answer.lesson11 &&
    answer.reflection?.startsWith(answer.verify + " ")
    ? answer.reflection.slice(answer.verify.length).trim()
    : answer?.reflection;
  const guide = answer && practiceGuide(answer);
  function record(repeat: boolean) {
    if (!skill || rated) return;
    const ninthKey = "ref-ninth-" + answer?.symbol;
    const example = savedNinth(skill, ninthKey) ? ninthKey
      : answer?.review_topic && answer.clips?.length && examplePrompt(skill, answer.topic)
        ? answer.topic : undefined;
    setRated(true);
    setPrefs((p) => ({
      ...p,
      attempts: [
        {
          skill,
          example,
          title: (comparison
            ? answer?.summary
            : reviewTitle(answer)
          )?.slice(0, 64),
          date: Date.now(),
          repeat,
        },
        ...p.attempts,
      ].slice(0, 32),
    }));
  }
  const [lab,openLab]=useState<string|undefined>(()=> !ear && new URLSearchParams(location.search).get("workshops")==="1" ? "" : undefined);
  const activeLabs=usePublishedLabs(prefs.attempts.some(a=>a.skill.startsWith("ref-lab-")));
  const stats = reviewSchedule(prefs.attempts.filter(a=>!a.skill.startsWith("ref-lab-") || activeLabs.includes(a.skill)));
  const currentReview = reviewKey && stats.find((s) => s.topic === reviewKey);
  const openKey=lab ?? (currentReview && currentReview.topic?.startsWith("ref-lab-") ? currentReview.topic.slice(8) : undefined);
  function chooseCard(card: ReviewCard) {
    removeB();
    void submit(undefined, undefined, card);
  }
  return (
    <section
      className={
        "mixCoach atelierCoachDesk" +
        (ear ? "" : " teacherDesk") +
        (focus ? " focusMode" : "")
      }
      aria-label="Trợ lý học nhạc"
    >
      <div className="atelierCoachTopHead">
        <div className="coachTitleInline">
          <small>{ear ? "BÀI NGHE · EQ" : "STUDIO / COACH"}</small>
          <h2>{ear ? "Hỏi về bài này" : "AI Coach · Phân tích bài của tôi"}</h2>
          {!ear && (
            <span className="coachClipContext">
              {file
                ? data
                  ? `· Đoạn ${data.start.toFixed(3)}s (${data.duration.toFixed(3)}s)`
                  : `· Bản A: ${file.name.slice(0, 32)}`
                : "· Hỏi kiến thức hoặc đo tệp A"}
            </span>
          )}
        </div>
        {!ear && (
          <div className="sessionActions tools atelierSessionPills">
            <StudyShelf
              workshops={()=>openLab("")}
              key={"shelf-"+scope}
              daw={daw === "other" ? "" : daw}
              disabled={busy}
              choose={chooseCard}
            />
            <button
              type="button"
              onClick={() => {
                clearTurn();
                ask("");
              }}
            >
              Cuộc trò chuyện mới
            </button>
            <button
              type="button"
              aria-pressed={focus}
              onClick={() => setFocus(!focus)}
            >
              Tập trung
            </button>
          </div>
        )}
      </div>

      {cloud&&<small>Gửi câu hỏi đã lọc và căn cứ tới {settings.model} · dự phòng {settings.estimate} USD/lượt. <Link to="/profile">Cài đặt</Link></small>}
      <form
        className="askDesk atelierAskForm"
        onSubmit={(e) => {
          e.preventDefault();
          void submit();
        }}
      >
        <div className="atelierPromptPillCard">
          <span className="pillWaveGlyph" aria-hidden="true">
            <svg viewBox="0 0 28 22" fill="none">
              <line x1="2" y1="10" x2="2" y2="12" stroke="#d6b27c" strokeWidth="1.8" strokeLinecap="round" />
              <line x1="6" y1="7" x2="6" y2="15" stroke="#d6b27c" strokeWidth="1.8" strokeLinecap="round" />
              <line x1="10" y1="3" x2="10" y2="19" stroke="#f0d5a6" strokeWidth="1.9" strokeLinecap="round" />
              <line x1="14" y1="5" x2="14" y2="17" stroke="#d6b27c" strokeWidth="1.8" strokeLinecap="round" />
              <line x1="18" y1="2" x2="18" y2="20" stroke="#f0d5a6" strokeWidth="1.9" strokeLinecap="round" />
              <line x1="22" y1="7" x2="22" y2="15" stroke="#d6b27c" strokeWidth="1.8" strokeLinecap="round" />
              <line x1="26" y1="9.5" x2="26" y2="12.5" stroke="#d6b27c" strokeWidth="1.8" strokeLinecap="round" />
            </svg>
          </span>
          <label className="questionBox atelierPillInputBox">
            <span className="srOnlyFieldLabel">Câu hỏi cho Coach</span>
            <textarea
              rows={2}
              placeholder="Hỏi về FL Studio · Shift + Enter để xuống dòng"
              onKeyDown={e=>{
                if(e.key==="Enter" && !e.shiftKey && !e.nativeEvent.isComposing){
                  e.preventDefault();
                  if(!busy)e.currentTarget.form?.requestSubmit();
                }
              }}
              required
              maxLength={500}
              value={question}
              onChange={(e) => {
                reset(!!answer?.conversation?.composition && !!answer.clips?.length,teacher);
                setSelection(undefined);
                ask(e.target.value);
              }}
            />
          </label>
          {busy ? (
            <button type="button" className="pillCancelBtn" onClick={()=>{
              reset();
              if(cloud)say("Đã hủy. Lượt đã gửi vẫn có thể tính phí.");
            }}>
              Hủy
            </button>
          ) : (
            <button className="cta atelierPillSubmitBtn" type="submit">
              Hỏi Coach
            </button>
          )}
        </div>

        {!ear && (
          <div className="atelierCoachMicroConsole">
            <div className="tools microRow">
              <button
                type="button"
                aria-pressed={knowledge}
                onClick={() => {
                  removeB();
                  readOnly(true);
                }}
              >
                Hỏi kiến thức
              </button>
              <button
                type="button"
                aria-pressed={!knowledge}
                onClick={() => {
                  reset();
                  setSelection(undefined);
                  readOnly(false);
                }}
              >
                Phân tích bài
              </button>
              <label className="microField">
                DAW chính
                <select
                  value={daw}
                  onChange={(e) => {
                    reset();
                    setSelection(undefined);
                    setTurns([]);
                    session.current = { previous: "", marker: [] };
                    setPrefs({ ...prefs, daw: e.target.value });
                  }}
                >
                  <option>FL Studio</option>
                  <option>Ableton Live</option>
                  <option>Audacity</option>
                  <option value="other">Phần mềm khác</option>
                </select>
              </label>
              {daw === "other" && (
                <label className="microField">
                  Tên DAW
                  <input
                    maxLength={120}
                    value={prefs.daw === "other" ? "" : prefs.daw}
                    placeholder="Tên trên hồ sơ"
                    onFocus={() => setEditingDaw(true)}
                    onBlur={() => setEditingDaw(false)}
                    onChange={(e) => setPrefs({ ...prefs, daw: e.target.value || "other" })}
                  />
                </label>
              )}
              {!blind&&!inCheck()&&<button type="button" aria-pressed={teacher}
                onClick={()=>{reset();enable(false);selectManual(true);setTeacher(!teacher)}}>Gemini · gia sư</button>}
              <label className="microField">
                Cách giải thích{" "}
                <select
                  value={prefs.level}
                  onChange={(e) => {
                    reset();
                    setPrefs({
                      ...prefs,
                      level: e.target.value as Prefs["level"],
                    });
                  }}
                >
                  <option value="new">Mới học</option>
                  <option value="basic">Đã biết cơ bản</option>
                  <option value="deep">Đi sâu</option>
                </select>
              </label>
            </div>

            <div className="tools microRow">
              <label className="microField growField">
                Mục tiêu buổi học
                <input
                  maxLength={120}
                  value={prefs.goal}
                  placeholder="Ví dụ · Giữ bass rõ ở loa mono"
                  onChange={(e) => {
                    reset();
                    setPrefs({ ...prefs, goal: e.target.value });
                  }}
                />
              </label>
              <label className="microField">
                Thể loại (tùy chọn)
                <input
                  maxLength={60}
                  value={genre}
                  onChange={(e) => {
                    reset();
                    session.current.conversation = undefined;
                    style(e.target.value);
                  }}
                  placeholder={prefs.genre || "Trap / R&B"}
                />
              </label>
            </div>
          </div>
        )}
      </form>
      {teacher&&!blind&&<TeacherControls stop={()=>{
        reset();setTeacher(false);
        void stopDaily().then(()=>say("Đã thu hồi quyền hằng ngày.")).catch(()=>say("Đã dừng tại đây. Chưa xác nhận thu hồi ở máy chủ."));
      }}/>}
      {!ear && !file && !focus && daw === "FL Studio" && !turns.length && !busy && !answer && (
        <div className="flStarters" role="group" aria-label="Bắt đầu với FL Studio">
          <strong>Bắt đầu với FL Studio</strong>
          <Link to="/learn/song">Làm bài nhạc đầu tiên →</Link>
          {flStarters.map(([label, prompt]) => (
            <button
              type="button"
              key={label}
              onClick={() => {
                readOnly(true);
                void submit(undefined, prompt);
              }}
            >
              {label}
            </button>
          ))}
        </div>
      )}
      {inCheck()&&<p>Đang tự kiểm tiếng vỗ tay. <Link to="/practice/clap?mode=listen">Quay lại bài nghe hoặc mở hướng dẫn</Link></p>}
      <span ref={notice} role={status ? "status" : undefined} aria-live="polite" style={{scrollMarginTop: 76}}>
        {status || (answer && <span className="coachAnnounce">Coach đã trả lời. Xem hướng dẫn bên dưới.</span>)}
      </span>
      {!ear && openKey!==undefined && <Workshops key={"workshops-"+scope} initial={openKey} stop={stop}
        close={()=>{openLab(undefined);review(undefined)}}
        rate={(lesson,repeat)=>setPrefs(p=>({...p,attempts:[
          {skill:"ref-lab-"+lesson.id,title:lesson.title,date:Date.now(),repeat},...p.attempts
        ].slice(0,32)}))}/>}
      {!ear && openKey===undefined && currentReview && (
        <RecallPanel key={currentReview.name} item={currentReview} close={() => review(undefined)} choose={(card) => {
          const example = currentReview.example;
          const prompt = examplePrompt(card.topic, example);
          const symbol = savedNinth(card.topic, example);
          chooseCard(example && prompt
            ? { ...card, chapter: card.topic, topic: symbol ? card.topic : example, symbol, prompt }
            : card);
        }} />
      )}
      {answer && (
        <article
          ref={responsePanel}
          className={"auroraCoachReply" + (blind ? " isBlind" : "")}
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
          {!blind&&!!answer.conversation?.pending?.length&&<p>Còn lại · {answer.conversation.pending.map(t=>({
            vocal:"độ rõ lời hát",bass:"kick và bass",timing:"độ nhún",section:"chênh lệch giữa các đoạn"
          })[t]).join(" · ")} <button type="button" disabled={busy} onClick={()=>void submit(undefined,"Còn phần kia thì sao?")}>Tiếp tục ý sau</button></p>}
          {!blind && answer.lesson11 && <Teaching lesson={answer.lesson11}/>}
          {prefs.goal && <p>Mục tiêu · {prefs.goal}</p>}
          {answer.lesson11 ? <details><summary>Hướng dẫn tại máy</summary>{answer.summary}</details> : <h3>{answer.summary}</h3>}
          {answer.first_song && <Link className="cta" to={"/learn/song"+(answer.song_style?"?style="+answer.song_style:"")}>Làm bài nhạc đầu tiên →</Link>}
          {answer.lesson11 ? null : comparison ? (
            <div
              className="coachComparison"
              aria-label="So sánh từng công cụ"
              role="group"
            >
              {comparison.map(({ source, explanation, action, check }) => (
                <div key={source.id}>
                  <h4>
                    <a href={source.url} target="_blank" rel="noreferrer">
                      {source.title} ↗
                    </a>
                  </h4>
                  <p>{explanation}</p>
                  <small>Thử trong dự án</small>
                  <p className="firstAction">{action}</p>
                  <small>Nghe và kiểm tra</small>
                  <p>{check}</p>
                </div>
              ))}
            </div>
          ) : (
            <>
              {answer.scope !== "missing" && (
                <div className="atelierActionHeader">
                  <small>
                    HÀNH ĐỘNG TRONG {daw === "other" ? "DAW" : daw.toUpperCase()}
                  </small>
                </div>
              )}
              <div className="atelierKeycapActionRow">
                {!blind && answer.scope !== "missing" && daw === "FL Studio" &&
                  /\b(?:F[4-9]|Ctrl\+[ADCVX])\b/i.test(answer.next_action) && (
                  <span className="flKeycapsCol" aria-hidden="true">
                    {[...new Set(answer.next_action.match(/\b(?:F[4-9]|Ctrl\+[ADCVX])\b/gi))].map(key=>
                      <kbd key={key}>{key}</kbd>)}
                  </span>
                )}
                <p className="firstAction">
                  {blind
                    ? "Nghe lần lượt A, B và X. Chọn mẫu giống X trước khi xem lời giải."
                    : answer.style_focus
                      ? answer.mix_prompt
                      : answer.next_action}
                </p>
              </div>
              {teacher&&!blind&&<Tutor key={answer.teacher15?.id??"none"} ticket={answer.teacher15} chat={chatTicket}/>}
              {answer.explanation && (
                <div className="atelierEvidenceBox">
                  <small className="evidenceEyebrow" aria-hidden="true">
                    {answer.observations?.length?"BẰNG CHỨNG ĐO & GIỚI HẠN ÂM HỌC":"GIẢI THÍCH"}
                  </small>
                  <p>{answer.explanation}</p>
                  {!!(answer.limitations ?? []).length && (
                    <small className="evidenceLimitPreview" aria-hidden="true">
                      Giới hạn: {answer.limitations![0]}
                    </small>
                  )}
                </div>
              )}
            </>
          )}
          {(answer.listen_window ?? []).length > 0 && (
            <b>
              Nghe tại mốc ·{" "}
              {(answer.listen_window ?? []).map((n) => n.toFixed(3)).join("–")}{" "}
              s
            </b>
          )}
          {answer.conversation?.subject === "compose" && answer.conversation.composition && (
            <div className="tools">
              <strong>{answer.conversation.composition.key}{answer.conversation.composition.mode==="major"?" trưởng":"m"} · {answer.conversation.composition.tempo} BPM · {answer.conversation.composition.bars} ô</strong>
              {!!answer.preview_revision && !blind && <>
                <button disabled={busy} type="button" onClick={()=>void submit(undefined,"Áp dụng bản thử")}>Áp dụng bản thử</button>
                <button disabled={busy} type="button" onClick={()=>void submit(undefined,"Giữ bản hiện tại")}>Bỏ bản thử</button>
              </>}
              {!answer.preview_revision && <button type="button" onClick={() => {
                setPrefs(p=>({...p,loop:answer.conversation?.composition ?? undefined}));
                say("Đã thêm vòng vào bản nháp. Bấm Lưu mục tiêu và bài ôn trong Ghi nhớ trên máy để giữ cho buổi sau.");
              }}>Thêm vòng vào bản nháp</button>}
              {answer.conversation.undo && <button type="button" onClick={() => void submit(undefined,"Hoàn tác")}>Hoàn tác thay đổi</button>}
              {!blind && answer.clips?.map((clip,i)=>clip.midi && clip.revision===(answer.preview_revision||answer.conversation?.revision) && (
                <a key={clip.name} download={`loop-${i?"B":"A"}.mid`} href={`data:audio/midi;base64,${clip.midi}`}>
                  Tải MIDI {i?"B":"A"} · {clip.harmony?.length} ô
                </a>
              ))}
            </div>
          )}
          {answer.conversation?.subject==="compose" && answer.conversation.composition?.style &&
            answer.conversation.composition.bars>=2 && (
            <div className="tools styleLessons" role="group" aria-label="Chọn cách nghe">
              <strong>{answer.style_focus ? "Nghe cách phối" : "Nghe hòa âm"}</strong>
              <button type="button" onClick={()=>void submit(undefined,"Nghe thử")}>Nghe hòa âm</button>
              {(answer.conversation.composition.style==="Trap" ? ["Cụm hi-hat","Nhấn nhẹ","Khoảng trống"] :
                ["Modern Pop","Pop Ballad"].includes(answer.conversation.composition.style) ? ["Điểm vào hook","Đón phách","Chừa chỗ"] :
                ["Xếp bè","Nốt màu","Rải hợp âm"]).map((name,i)=>(
                <button type="button" key={name} aria-pressed={answer.style_focus===i+1}
                  onClick={()=>void submit(undefined,"Nghe cách phối "+(i+1))}>{name}</button>))}
              {!!answer.style_focus && <button type="button" onClick={()=>void submit(undefined,
                "Nghe cách phối "+answer.style_focus+(answer.style_solo?"":" riêng"))}>
                {answer.style_solo?"Trở lại bản phối":"Nghe riêng lớp đang học"}</button>}
            </div>
          )}
          {answer.mix_prompt && !answer.demo_seconds && (
            <div className="tools">
              <button type="button" onClick={() => void submit(undefined, "Nghe ví dụ A/B")}>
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
              {" · "}{Number(answer.demo_seconds?.toFixed(2))} giây mỗi lượt
            </b>
          )}
          {answer.mix_prompt && answer.demo_seconds && answer.clips?.length === 2 ? (
            <ListeningComparison
              key={[answer.topic, answer.symbol, answer.preview_revision, answer.conversation?.revision, answer.style_focus, answer.style_solo].join('/')}
              prompt={answer.style_focus ? "Chuyển A/B tại cùng vị trí. Tự mô tả điểm khác trước khi xem cách làm." : answer.mix_prompt}
              onBlind={setBlind}
              revealText={answer.style_focus ? answer.next_action : undefined}
              clips={answer.clips}
              range={[0, answer.demo_seconds]}
              stop={stop}
              say={say}
            />
          ) : !!answer.clips?.length && (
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
          )}
          {!!(answer.observations ?? []).length && (
            <details
              open={(answer.observations ?? []).some((o) =>
                o.id.startsWith("B."),
              )}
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
            <div className="tools" role="group" aria-label={answer.topic === "choose-editor"
              ? "Chọn phần mềm cho câu này"
              : answer.topic === "transfer-fl" ? "Chọn nội dung muốn chuyển từ FL Studio"
              : ["choose-editor-fl","choose-trim","export-help"].includes(answer.topic ?? "") ? "Chọn thao tác cần làm"
              : answer.choices.length === 1 ? "Chọn bài theo công cụ" : "Chọn nội dung cần ghi"}>
              {answer.choices.map((choice) => (
                <button
                  key={choice}
                  type="button"
                  onClick={() => {
                    if (answer.topic !== "choose-editor") return void submit(undefined, choice);
                    if (choice === "FL Studio" || choice === "Audacity" || choice === "Ableton Live")
                      void submit(undefined, question, undefined, choice);
                  }}
                >
                  {choice}
                </button>
              ))}
            </div>
          )}
          {!!answer.style_focus && !blind && <details>
            <summary>Đối chiếu với Piano roll sau khi nghe</summary>
            <p>{answer.next_action}</p>
          </details>}
          {!answer.lesson11 && !comparison && answer.verify && (
            <>
              {answer.symbol && !answer.demo_seconds && <small>Tự kiểm tra với bài tập gốc trong DAW</small>}
              <p>{answer.verify}</p>
            </>
          )}
          {!ear && skill && answer.scope !== "missing" && (
            <div className="tools">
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
          {!blind && answer.cloud && <Receipt audit={answer.cloud}/>}
          {!blind && answer.cloud?.status==="fallback" && !version && ["busy","timeout","network","http_429","http_503"].includes(answer.cloud.reason??"") &&
            <button type="button" disabled={busy} onClick={()=>void submit()}>Thử lại · có thể tính phí</button>}
          {!blind && !!answer.trace12?.length && <EvidenceDetails steps={answer.trace12}
            sources={answer.sources} limit={answer.limitations?.[0]} check={answer.verify}/>}
          {!answer.cloud && answer.inference && <details className="inference">
            <summary>{{off:"Ollama tắt",rules:"Đã dùng quy tắc",ask:"Cần hỏi lại",applied:"AI đã hỗ trợ",fallback:"Đã quay về ngoại tuyến"}[answer.inference.status ?? 'off']}</summary>
            <small>{answer.inference.calls} lần suy luận · {answer.inference.elapsed_ms} ms · {answer.inference.input_tokens} token vào · {answer.inference.output_tokens} token ra</small>
            <p>{answer.inference.received} {answer.inference.device} · {answer.inference.applied_field || answer.inference.reason}</p>
            <code style={{overflowWrap:"anywhere"}}>{answer.inference.request_id} {answer.inference.digest}</code>
          </details>}
          {!answer.cloud && !cloud && !teacher && <small>Gemini tắt · </small>}
          {answer.retrieval && <small>Tra cứu trên máy · {answer.retrieval === "Agent 12" ? "kiểm tra và tìm bổ sung" : answer.retrieval === "Graph 12" ? "liên kết bài học" : answer.retrieval}</small>}
          {answer.fallback && <p role="status">{answer.fallback}</p>}
          {!blind && !answer.first_song && answer.scope==="knowledge" && <StudyLink source={answer.sources?.[0]?.id.split(":")[0]}/>}
          {!blind && answer.practice13 && <Link to={"/learn/self/"+answer.practice13.id}>Tự luyện · {answer.practice13.goal}</Link>}
          {reflection && <p className="coachFollowUp"><strong>{reflection}</strong></p>}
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
                  {answer.scope === "knowledge" && answer.next_action.includes(answer.practice)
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
                        ? guide?.task ?? answer.practice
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
              <p>
                Chọn sau khi nghe lại. Mỗi lượt chỉ ghi một lần, không cấp XP.
              </p>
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
          <details open>
            <summary>Nguồn và giới hạn</summary>
            {(answer.limitations ?? []).map((l) => (
              <p key={l}>{l}</p>
            ))}
            {(answer.sources ?? []).map((s) => {
              const coverage = sourceCoverage(answer, s.id);
              const note = additionalNote(answer, s.note);
              return (
                <p key={s.id}>
                  {coverage && <small className="sourceCoverage">{coverage}</small>}
                  <a href={s.url} target="_blank" rel="noreferrer">
                    {sourceLabel(s)}
                  </a>
                  {s.revision && <small className="sourceRevision">
                    {s.applicability} · Bản mục {s.revision} · {s.checked ? "Ghi nhận "+s.checked : "Thiếu ngày kiểm"}
                  </small>}
                  {note && (
                    <span className="sourceNote">
                      {answer.topic?.startsWith("ref-minor-") && "Ví dụ gốc trong bài học · "}
                      {answer.topic?.startsWith("ref-beats-") && "Thử thêm với cặp tần số khác · "}
                      {note}
                    </span>
                  )}
                </p>
              );
            })}
          </details>
          {answer.lesson_id && (
            <Link to={"/learn/" + answer.lesson_id}>Mở bài liên quan →</Link>
          )}
        </article>
      )}
      {!ear && !blind && !focus && <Inspection14 key={JSON.stringify(["inspection",scope,prefs.goal,prefs.level,genre,epoch])} stop={stop} teacher={teacher}/> }
      {!ear && !blind && !focus && <CoachBook14 key={"book"+scope}/> }
      {!ear&&!blind&&!focus&&<CoachNotebook data={data} genre={genre||prefs.genre||""} previous={turns.at(-1)?.summary}/>}
      {!ear && !blind && !focus && <div className="atelierCoachMicroConsole"><div className="tools microRow">
              <label className="microCheck">
                <input
                  type="checkbox"
                  disabled={teacher}
                  checked={local}
                  onChange={(e) => {
                    reset();
                    enable(e.target.checked);
                  }}
                />{" "}
                <span>Dùng Ollama trên máy</span>
              </label>
              <label className="microCheck">
                <input type="checkbox" checked={rerank} onChange={e=>{reset();rank(e.target.checked)}}/>
                <span>Thử xếp hạng MiniLM</span>
              </label>
            </div>

            {local && (
              <div className="tools microRow">
                <label className="microField">Mô hình
                  <select value={model} onChange={e=>{reset();chooseModel(e.target.value as typeof model)}}>
                    <option>qwen2.5:0.5b</option><option>qwen3:4b-instruct-2507-q4_K_M</option><option>qwen3:8b-q4_K_M</option>
                  </select>
                </label>
                <label className="microField">Thiết bị
                  <select value={device} onChange={e=>{reset();place(e.target.value as typeof device)}}>
                    <option value="auto">Tự động · GPU nếu có</option><option value="cpu">Chỉ CPU</option>
                  </select>
                </label>
                <button type="button" onClick={()=>{reset();chooseModel("qwen2.5:0.5b");place("cpu");rank(false)}}>Cấu hình 4.0</button>
                {device==="auto" && model.startsWith("qwen3:8b") && (
                  <div className="modelWarning" role="status">
                    <p>8B cần nhiều bộ nhớ GPU. Nếu màn hình từng chớp đen, hãy chọn CPU. Phản hồi sẽ chậm hơn.</p>
                    <button type="button" onClick={()=>{reset();place("cpu")}}>Dùng 8B trên CPU</button>
                  </div>
                )}
              </div>
            )}
      </div>}
      <div hidden={focus} className="coachPanels">
        {!ear && (
          <div className="memoryBox">
            <CoachMemory
              prefs={prefs}
              openHistory={openHistory}
              resumeLoop={(composition) => {
                clearTurn();
                session.current.conversation = {subject:"compose",composition};
                void submit(undefined,"Quay lại hợp âm");
              }}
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
            key={"review-"+scope}
            genre={genre || prefs.genre}
            stop={stop}
            history={prefs.submissions}
            add={(row) =>
              setPrefs((p) => ({ ...p, submissions: [row, ...p.submissions] }))
            }
          />
        )}
        {file && !knowledge && (
          <details key={"meter" + scope}>
            <summary>Đo theo ô nhịp · tempo cố định</summary>
            <p>
              Điền đủ bốn ô khi hỏi theo ô nhịp. Khoảng ô 3 đến 5 bao gồm cả ô
              5.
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
            <details>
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
              update={(submissions) => setPrefs((p) => ({ ...p, submissions }))}
              plan={(review) => setPrefs((p) => ({ ...p, review }))}
            />
          )}
          {stats.length > 0 && (
            <details>
              <summary>Lịch ôn · {stats.length} kỹ năng</summary>
              <p>
                Tối đa 32 lượt gần nhất. Mỗi ngày lấy lần tự đánh giá cuối cùng
                để so sánh. Lưu hồ sơ để xem lại sau.
              </p>
              {stats.map((s) => (
                <div className="scheduledLesson" key={s.name}>
                  <p>{s.label} · cần tập lại {s.repeat}/{s.count} lần · ôn{" "}
                    {new Date(s.due).toLocaleDateString("vi-VN")}</p>
                  {s.days.length > 1 && <PracticeComparison key={scope} item={s} />}
                  {s.topic && <button type="button" disabled={busy}
                    aria-label={"Ôn ngay · " + s.label}
                    onClick={() => { reset(); review(s.topic); }}>Ôn ngay</button>}
                </div>
              ))}
              <button
                type="button"
                onClick={() => { review(undefined); setPrefs({ ...prefs, attempts: [] }); }}
              >
                Xóa lịch ôn trong phiên
              </button>
            </details>
          )}
        </div>
      )}
      {file && !knowledge && (
        <details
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
                  choose(e.target.files?.[0]);
                  confirm(false);
                }}
              />
            </label>
          )}
          <label>
            <input
              type="checkbox"
              checked={aligned}
              onChange={(e) => {
                reset();
                confirm(e.target.checked);
              }}
            />{" "}
            Tôi đã căn cùng mốc
          </label>
          {version && (
            <button type="button" onClick={removeB}>
              Bỏ B · {version.name.slice(0, 32)}
            </button>
          )}
          <button
            disabled={busy || !expanded || !version || !aligned}
            onClick={() => submit(version)}
          >
            Đối chiếu tại mốc A
          </button>
        </details>
      )}
    </section>
  );
}

function StudyLink({source}:{source?:string}){
  const next:Record<string,[string,string]>={
    "rb-voicing":["rnb","Dẫn bè R&B"],
    "fl-velocity":["trap","Hi-hat Trap · tách lực và nhịp"],
    "fl-swing-mix":["trap","Hi-hat Trap · giữ độ nhún"],
    "pop-verse":["pop","Pop · mốc vào hook"]
  };
  const path=source&&next[source];
  return path?<Link className="studyLink" to={"/learn/song?style="+path[0]}>Thử 4 ô · {path[1]} →</Link>:null;
}
