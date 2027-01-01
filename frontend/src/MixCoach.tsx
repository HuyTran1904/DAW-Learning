import { TeacherControls, stopDaily, studyHeader, closeChat } from "./Teacher15";
import { inCheck } from "./ClapCheck";
import { useProvider, action } from "./CloudCoach";
import { useLayoutEffect, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { blank, type Prefs } from "./CoachMemory";
import { examplePrompt, savedNinth } from "./reviewExample";
import { RecallPanel } from "./RecallPanel";
import { progressSummary, reviewSchedule } from "./reviewSchedule";
import { reviewRecall } from "./submissionMetrics";
import type { Advice, Analysis, CoachQuestion, Lesson, StudyCard } from "./models";
import { Workshops, usePublishedLabs } from "./Workshops";
import { StudyShelf } from "./StudyShelf";
import { practiceGuide, reviewTitle } from "./practiceGuide";
import { MixCoachResponse } from "./MixCoachResponse";
import { MixCoachDrawers } from "./MixCoachDrawers";
import { MixSettingsPopover } from "./MixSettingsPopover";
import { MixHistoryTab } from "./MixHistoryTab";
import type { SpectrumBandId } from "./MixSpectrumPanel";
import type { Version } from "./models";
import "./mix.css";
import "./styles/mixcoach-calm.css";

const MIX_QUICK_TIPS: readonly {
  id: string;
  band: SpectrumBandId;
  title: string;
  param: string;
  callout: string;
  prompt: string;
}[] = [
  {
    id: "lowmid",
    band: "lowmid",
    title: "Giảm dày vùng Low-Mid",
    param: "Cut -2.5 dB @ 280 Hz · Q 1.6",
    callout: "Low-Mid · Cut -2.5 dB @ 280 Hz",
    prompt: "Bản mix nghe hơi đục ở vùng Low-Mid 250–350 Hz, nên cắt EQ như thế nào trong FL Studio?",
  },
  {
    id: "sub",
    band: "sub",
    title: "Tách Sub & Kick vùng trầm",
    param: "HPF 30 Hz · Sidechain 60 Hz",
    callout: "Sub · Tách Kick & 808 @ 60 Hz",
    prompt: "Bass có che kick không? Cách kiểm tra và tách kick với 808 ở vùng trầm?",
  },
  {
    id: "vocal",
    band: "midvocal",
    title: "Mở độ rõ Vocal & Presence",
    param: "Bell +1.8 dB @ 3.2 kHz · Q 1.4",
    callout: "Mid-Vocal · +1.8 dB @ 3.2 kHz",
    prompt: "Làm sao cho vocal rõ mặt trong bản mix mà không bị chói ở 2–4 kHz?",
  },
  {
    id: "peak",
    band: "high",
    title: "Kiểm soát True Peak & Air",
    param: "Ceiling -1.0 dBTP · Shelf 10 kHz",
    callout: "High · Ceiling -1.0 dBTP",
    prompt: "Sao gộp mono lại mất tiếng và làm sao giữ True Peak dưới -1.0 dBTP?",
  },
];

function inferBandFromText(text: string): SpectrumBandId | null {
  const low = text.toLowerCase();
  if (/\b(?:sub|30\s*hz|40\s*hz|50\s*hz|60\s*hz)\b/.test(low)) return "sub";
  if (/\b(?:low-?mid|250|280|300|350|400|đục|dày)\b/.test(low)) return "lowmid";
  if (/\b(?:bass|kick|808|100\s*hz|120\s*hz)\b/.test(low)) return "bass";
  if (/\b(?:vocal|mid|presence|2\.?5\s*k|3\s*k|3\.?2\s*k|lời hát)\b/.test(low)) return "midvocal";
  if (/\b(?:high|air|peak|sáng|chói|10\s*k|12\s*k|ceiling)\b/.test(low)) return "high";
  return null;
}

type ReviewCard = StudyCard & { chapter?: string; symbol?: string };

const flStarters = [
  ["Phát cả bài", "Vì sao bấm Play mà chỉ nghe một Pattern?"],
  ["Gõ nhịp đặt BPM", "Làm sao gõ theo ý tưởng để đặt BPM trong FL?"],
  ["Hiện nốt mờ", "Làm sao hiện nốt kênh khác trong Piano roll?"],
  ["Tạo nhấn hi-hat", "Đổi lực hi-hat có tạo điểm nhấn khi giữ nguyên lưới?"],
] as const;

function mainDaw(value: string): NonNullable<CoachQuestion["daw"]> {
  const label = value.trim().toLowerCase();
  if (
    !label ||
    /^(?:fl(?:\s*studio)?|fruity loops)(?:\s*\d[\d.]*)?(?: (?:producer|signature|fruity|all plugins) edition)?$/.test(
      label,
    )
  )
    return "FL Studio";
  if (/^(?:ableton(?: live)?|live)(?:\s*\d[\d.]*)?$/.test(label))
    return "Ableton Live";
  return label === "audacity" ? "Audacity" : "other";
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
  dockTab: controlledDockTab,
  onChangeDockTab,
  focus: controlledFocus,
  onToggleFocus,
  activeBand = "all",
  onHighlightBand,
  recentVersions = [],
}: {
  file?: File;
  data?: Analysis;
  stop?: () => void;
  epoch?: number;
  clearAttachment?: () => void;
  ear?: boolean;
  lessons?: Lesson[];
  openHistory?: boolean;
  dockTab?: "coach" | "history";
  onChangeDockTab?: (tab: "coach" | "history") => void;
  focus?: boolean;
  onToggleFocus?: (next: boolean) => void;
  activeBand?: SpectrumBandId;
  onHighlightBand?: (band: SpectrumBandId, callout?: string) => void;
  recentVersions?: Version[];
}) {
  const initialQuestion = ear
    ? "Cách nghe EQ trong bài này?"
    : "Sao gộp mono lại mất tiếng?";
  const [question, ask] = useState(initialQuestion);
  const [turns, setTurns] = useState<{ question: string; summary: string }[]>(
    [],
  );
  const [localFocus, setLocalFocus] = useState(false);
  const focus = controlledFocus ?? localFocus;
  const setFocus = (next: boolean) => {
    setLocalFocus(next);
    onToggleFocus?.(next);
  };
  const [localTab, setLocalTab] = useState<"coach" | "history">(
    openHistory ? "history" : "coach",
  );
  const dockTab = controlledDockTab ?? localTab;
  const setDockTab = (tab: "coach" | "history") => {
    setLocalTab(tab);
    onChangeDockTab?.(tab);
  };
  const [settingsOpen, setSettingsOpen] = useState(false);
  const segWrapRef = useRef<HTMLDivElement>(null);
  const [segSlider, setSegSlider] = useState({ left: 3, width: 140 });

  useLayoutEffect(() => {
    const syncSlider = () => {
      const wrap = segWrapRef.current;
      if (!wrap) return;
      const btn = wrap.querySelector<HTMLButtonElement>(
        `button[data-tab="${dockTab}"]`,
      );
      if (btn) setSegSlider({ left: btn.offsetLeft, width: btn.offsetWidth });
    };
    syncSlider();
    window.addEventListener("resize", syncSlider);
    return () => window.removeEventListener("resize", syncSlider);
  }, [dockTab, focus, recentVersions.length]);
  const [genre, style] = useState("");
  const [blind, setBlind] = useState(false);
  const [answer, show] = useState<Advice>();
  const [status, say] = useState("");
  const [busy, wait] = useState(false);
  const responsePanel = useRef<HTMLElement>(null);
  const notice = useRef<HTMLSpanElement>(null);

  useLayoutEffect(() => {
    if (ear) return;
    const node = answer
      ? responsePanel.current
      : !busy && status
        ? notice.current
        : null;
    const scroller = node?.closest(".calmCoachScrollBody");
    if (node && scroller instanceof HTMLElement) {
      scroller.scrollTop = Math.max(0, node.offsetTop - 12);
    }
  }, [answer, busy, ear, status]);

  const [rerank, rank] = useState(false);
  const [model, chooseModel] =
    useState<NonNullable<CoachQuestion["model"]>>("qwen2.5:0.5b");
  const [device, place] =
    useState<NonNullable<CoachQuestion["device"]>>("cpu");
  const settings = useProvider();
  const [override, enable] = useState<boolean>();
  const local = override ?? (!ear && settings?.provider === "ollama");
  const [teacher, setTeacher] = useState(false);
  const [manual, selectManual] = useState(false);
  const cloud =
    !manual &&
    !teacher &&
    !ear &&
    !local &&
    settings?.provider === "gemini";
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
  const chatTicket = useRef<string | null>(null);
  const session = useRef<{
    previous: string;
    marker: number[];
    symbol?: string;
    conversation?: CoachQuestion["conversation"];
  }>({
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
    if (!writing) closeChat(chatTicket);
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
    if (
      !ear &&
      !file &&
      stats.length &&
      /\b(?:tu danh gia|lich on|bai tu on)\b/.test(q) &&
      /\b(?:tien bo|tien trien|thay doi|so sanh|so voi|ket qua|tinh hinh)\b/.test(
        q,
      ) &&
      !/\d|\b(?:mono|lufs|tep|file|ban thu|midi|giay|bai nop|dap an|bo qua)\b/.test(
        q,
      )
    ) {
      const recent = stats.reduce((a, b) =>
        b.days[0].date > a.days[0].date ? b : a,
      );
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
            .map(
              (s) =>
                s.label + " (" + s.repeatDays + "/" + s.days.length + " ngày)",
            )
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

  async function submit(
    b?: File,
    shortcut?: string,
    picked?: ReviewCard,
    editor?: CoachQuestion["editor_choice"],
  ) {
    if (busy || pending.current) return;
    if (inCheck()) {
      say(
        "Hãy hoàn tất lượt tự kiểm clap hoặc mở hướng dẫn trước khi hỏi Coach.",
      );
      return;
    }
    const keepPlayer =
      !!answer?.conversation?.composition &&
      !!answer.clips?.length &&
      !picked &&
      !b &&
      !shortcut;
    reset(keepPlayer, teacher && !picked && !shortcut && !b);
    const card =
      picked ??
      (!shortcut && !b && selection?.prompt === question
        ? selection
        : undefined);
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
        : (file && !card && !shortcut && !knowledge
            ? "Đang đo trên máy · "
            : "") +
            "Đang tìm nguồn" +
            (local
              ? " · Đang xử lý cục bộ"
              : cloud && !blind && !card && !shortcut
                ? " · Đang chuẩn bị lời giải thích"
                : ""),
    );
    const timer = setTimeout(() => {
      if (pending.current !== abort) return;
      abort.abort();
      wait(false);
      say("Quá thời gian. Thử lại ở chế độ ngoại tuyến.");
    }, 115000);
    try {
      const body = JSON.stringify({
        question: card?.symbol
          ? "Nghe ví dụ A/B"
          : card
            ? "ôn kiến thức"
            : prompt,
        apply_preview:
          shortcut === "Áp dụng bản thử" && answer?.preview_revision
            ? {
                revision: answer.preview_revision,
                prompt: previewPrompt.current,
              }
            : undefined,
        goal: prefs.goal || prefs.longTerm,
        level: prefs.level,
        daw: ear ? "" : daw,
        editor_choice: editor,
        ...(card
          ? { previous: card.topic, symbol: card.symbol, marker: [] }
          : session.current),
        ...Object.fromEntries(
          Object.entries(meter)
            .filter(([, v]) => v !== "")
            .map(([k, v]) => [k, Number(v)]),
        ),
        genre: genre || prefs.genre,
        aligned: !!b && aligned,
        local: local && !demo,
        model,
        device,
        guided: true,
        cloud:
          cloud && !blind && !demo && !shortcut && !card
            ? action(settings)
            : undefined,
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
          ...(teacher && !blind && !demo && !card && !shortcut
            ? studyHeader("chat")
            : {}),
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
      if (
        !abort.signal.aborted &&
        card?.chapter &&
        (result.topic !== card.topic ||
          !result.clips.length ||
          (card.symbol
            ? result.symbol !== card.symbol || result.clips.length !== 2
            : result.review_topic !== card.chapter))
      ) {
        say(
          "Ví dụ này không còn khớp với bài học. Hãy chọn lại chương trong Tìm bài học.",
        );
        setSelection(undefined);
        return;
      }
      if (!abort.signal.aborted) {
        if (result.routing === "restricted") {
          show(result);
          say("");
          return;
        }
        if (
          keepPlayer &&
          result.keep_playing &&
          answer?.conversation?.revision === result.conversation?.revision
        ) {
          Object.assign(result, {
            clips: answer.clips,
            demo_seconds: answer.demo_seconds,
            preview_revision: answer.preview_revision,
            style_focus: answer.style_focus,
            style_solo: answer.style_solo,
          });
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
      if (pending.current === abort) {
        pending.current = null;
        wait(false);
      }
    }
  }

  const [rated, setRated] = useState(false);
  const skill = answer?.review_topic || answer?.topic;
  const comparison = answer && comparisonSteps(answer);
  const reflection =
    answer?.verify &&
    !comparison &&
    !answer.lesson11 &&
    answer.reflection?.startsWith(answer.verify + " ")
      ? answer.reflection.slice(answer.verify.length).trim()
      : answer?.reflection;
  const guide = answer && practiceGuide(answer);

  function record(repeat: boolean) {
    if (!skill || rated) return;
    const ninthKey = "ref-ninth-" + answer?.symbol;
    const example = savedNinth(skill, ninthKey)
      ? ninthKey
      : answer?.review_topic &&
          answer.clips?.length &&
          examplePrompt(skill, answer.topic)
        ? answer.topic
        : undefined;
    setRated(true);
    setPrefs((p) => ({
      ...p,
      attempts: [
        {
          skill,
          example,
          title: (comparison ? answer?.summary : reviewTitle(answer))?.slice(
            0,
            64,
          ),
          date: Date.now(),
          repeat,
        },
        ...p.attempts,
      ].slice(0, 32),
    }));
  }

  const [lab, openLab] = useState<string | undefined>(() =>
    !ear && new URLSearchParams(location.search).get("workshops") === "1"
      ? ""
      : undefined,
  );
  const activeLabs = usePublishedLabs(
    prefs.attempts.some((a) => a.skill.startsWith("ref-lab-")),
  );
  const stats = reviewSchedule(
    prefs.attempts.filter(
      (a) => !a.skill.startsWith("ref-lab-") || activeLabs.includes(a.skill),
    ),
  );
  const currentReview = reviewKey && stats.find((s) => s.topic === reviewKey);
  const openKey =
    lab ??
    (currentReview && currentReview.topic?.startsWith("ref-lab-")
      ? currentReview.topic.slice(8)
      : undefined);

  function chooseCard(card: ReviewCard) {
    removeB();
    void submit(undefined, undefined, card);
  }

  const composerForm = (
    <form
      className={"askDesk" + (ear ? "" : " mxDockComposer")}
      onSubmit={(e) => {
        e.preventDefault();
        if (dockTab !== "coach") setDockTab("coach");
        void submit();
      }}
    >
      {!ear && (
        <div className="mxComposerModeRow">
          <div className="mxModePair" role="group" aria-label="Chế độ hỏi">
            <button
              type="button"
              aria-pressed={!knowledge}
              className={!knowledge ? "isActive" : ""}
              onClick={() => {
                reset();
                setSelection(undefined);
                readOnly(false);
              }}
            >
              Phân tích bài
            </button>
            <button
              type="button"
              aria-pressed={knowledge}
              className={knowledge ? "isActive" : ""}
              onClick={() => {
                removeB();
                readOnly(true);
              }}
            >
              Hỏi kiến thức
            </button>
          </div>
          <span className="mxComposerDawTag studioMono">
            {daw === "other" ? "DAW" : daw}
            {local ? " · Ollama" : cloud ? " · Cloud" : " · Offline"}
          </span>
        </div>
      )}

      <div className="mxPromptCapsule">
        <label className="mxQuestionLabel">
          <span className="srOnlyFieldLabel">Câu hỏi cho Coach</span>
          <textarea
            rows={2}
            placeholder="Hỏi về mix, EQ hoặc FL Studio… (Enter để gửi)"
            onKeyDown={(e) => {
              if (
                e.key === "Enter" &&
                !e.shiftKey &&
                !e.nativeEvent.isComposing
              ) {
                e.preventDefault();
                if (!busy) e.currentTarget.form?.requestSubmit();
              }
            }}
            required
            maxLength={500}
            value={question}
            onChange={(e) => {
              reset(
                !!answer?.conversation?.composition && !!answer.clips?.length,
                teacher,
              );
              setSelection(undefined);
              ask(e.target.value);
            }}
          />
        </label>
        {busy ? (
          <button
            type="button"
            className="mxCancelBtn"
            onClick={() => {
              reset();
              if (cloud) say("Đã hủy. Lượt đã gửi vẫn có thể tính phí.");
            }}
          >
            Hủy
          </button>
        ) : (
          <button className="mxBtnChampagne mxSendBtn" type="submit">
            Hỏi Coach
          </button>
        )}
      </div>
    </form>
  );

  const detectedBand = answer
    ? inferBandFromText(`${answer.summary} ${answer.next_action}`)
    : null;

  return (
    <section
      className={
        "mixCoach mxCoachDock" +
        (ear ? " isEarCoach" : " calm-card") +
        (focus ? " isFocus" : "")
      }
      aria-label="Trợ lý học nhạc"
    >
      {/* Part 1 (flex-shrink: 0): Clean Header + Sliding Segmented Control */}
      <div className="mxDockHeader">
        <div className="mxDockTopRow">
          <div className="mxDockTitleBlock">
            <h2>{ear ? "Hỏi về bài này" : "AI MixCoach"}</h2>
          </div>

          {!ear && (
            <div className="mxDockActions">
              <StudyShelf
                workshops={() => openLab("")}
                key={"shelf-" + scope}
                daw={daw === "other" ? "" : daw}
                disabled={busy}
                choose={chooseCard}
              />
              <button
                type="button"
                className="mxSmallBtn"
                onClick={() => {
                  clearTurn();
                  ask("");
                }}
              >
                Mới
              </button>
              <button
                type="button"
                className={`mxSmallBtn${focus ? " isActive" : ""}`}
                aria-pressed={focus}
                title="Mở rộng cột AI MixCoach"
                onClick={() => setFocus(!focus)}
              >
                Tập trung
              </button>
              <MixSettingsPopover
                open={settingsOpen}
                onToggle={() => setSettingsOpen((v) => !v)}
                onClose={() => setSettingsOpen(false)}
                cloud={cloud}
                cloudModel={settings?.model}
                cloudEstimate={settings?.estimate}
                teacher={teacher}
                blind={blind}
                local={local}
                rerank={rerank}
                model={model}
                device={device}
                daw={daw}
                prefs={prefs}
                genre={genre}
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
                onChangeDaw={(val) => {
                  reset();
                  setSelection(undefined);
                  setTurns([]);
                  session.current = { previous: "", marker: [] };
                  setEditingDaw(val === "other");
                  setPrefs({
                    ...prefs,
                    daw: val === "other" ? "" : val,
                  });
                }}
                onEditCustomDaw={setEditingDaw}
                onChangePrefs={(next) => {
                  reset();
                  setPrefs(next);
                }}
                onChangeGenre={(g) => {
                  reset();
                  session.current.conversation = undefined;
                  style(g);
                }}
                onToggleTeacher={() => {
                  reset();
                  enable(false);
                  selectManual(true);
                  setTeacher(!teacher);
                }}
              />
            </div>
          )}
        </div>

        {!ear && (
          <p className="mxDockSubtitle">
            {file
              ? data
                ? `Đã đo ${data.start.toFixed(1)}–${(data.start + data.duration).toFixed(1)} s · ${file.name.slice(0, 26)}`
                : `Đã nạp ${file.name.slice(0, 28)} · Sẵn sàng hỏi`
              : "Chưa nạp tệp · Kéo WAV lên phổ tần hoặc hỏi ngay"}
          </p>
        )}

        {!ear && (
          <div
            className="mxDockSegControl"
            role="tablist"
            aria-label="Chuyển đổi AI MixCoach và Lịch sử nộp"
            ref={segWrapRef}
          >
            <span
              className="mxDockSegSlider"
              style={{
                transform: `translateX(${segSlider.left}px)`,
                width: `${segSlider.width}px`,
              }}
              aria-hidden="true"
            />
            <button
              type="button"
              role="tab"
              data-tab="coach"
              aria-selected={dockTab === "coach"}
              className={dockTab === "coach" ? "isActive" : ""}
              onClick={() => setDockTab("coach")}
            >
              AI MixCoach
            </button>
            <button
              type="button"
              role="tab"
              data-tab="history"
              aria-selected={dockTab === "history"}
              className={dockTab === "history" ? "isActive" : ""}
              onClick={() => setDockTab("history")}
            >
              Lịch sử nộp ({recentVersions.length + prefs.submissions.length})
            </button>
          </div>
        )}
      </div>

      {ear && composerForm}

      {/* Part 2 (flex: 1; min-height: 0; overflow-y: auto): Independent Scroll Body */}
      <div className="calmCoachScrollBody mxDockScrollBody" key={dockTab}>
        {!ear && dockTab === "history" ? (
          <MixHistoryTab
            scope={scope}
            genre={genre}
            stop={stop}
            versions={recentVersions}
            prefs={prefs}
            onUpdatePrefs={setPrefs}
            onGoToCoach={() => setDockTab("coach")}
          />
        ) : (
          <>
            {teacher && !blind && (
              <TeacherControls
                stop={() => {
                  reset();
                  setTeacher(false);
                  void stopDaily()
                    .then(() => say("Đã thu hồi quyền hằng ngày."))
                    .catch(() =>
                      say("Đã dừng tại đây. Chưa xác nhận thu hồi ở máy chủ."),
                    );
                }}
              />
            )}

            {inCheck() && (
              <p className="calmWarnNote">
                Đang tự kiểm tiếng vỗ tay.{" "}
                <Link to="/practice/clap?mode=listen">
                  Quay lại bài nghe hoặc mở hướng dẫn
                </Link>
              </p>
            )}

            <span
              ref={notice}
              className="calmCoachNotice"
              role={status ? "status" : undefined}
              aria-live="polite"
              style={{ scrollMarginTop: 76 }}
            >
              {status ||
                (answer && (
                  <span className="coachAnnounce">
                    Coach đã trả lời. Xem hướng dẫn bên dưới.
                  </span>
                ))}
            </span>

            {!ear && openKey !== undefined && (
              <Workshops
                key={"workshops-" + scope}
                initial={openKey}
                stop={stop}
                close={() => {
                  openLab(undefined);
                  review(undefined);
                }}
                rate={(lesson, repeat) =>
                  setPrefs((p) => ({
                    ...p,
                    attempts: [
                      {
                        skill: "ref-lab-" + lesson.id,
                        title: lesson.title,
                        date: Date.now(),
                        repeat,
                      },
                      ...p.attempts,
                    ].slice(0, 32),
                  }))
                }
              />
            )}

            {!ear && openKey === undefined && currentReview && (
              <RecallPanel
                key={currentReview.name}
                item={currentReview}
                close={() => review(undefined)}
                choose={(card) => {
                  const example = currentReview.example;
                  const prompt = examplePrompt(card.topic, example);
                  const symbol = savedNinth(card.topic, example);
                  chooseCard(
                    example && prompt
                      ? {
                          ...card,
                          chapter: card.topic,
                          topic: symbol ? card.topic : example,
                          symbol,
                          prompt,
                        }
                      : card,
                  );
                }}
              />
            )}

            {answer ? (
              <>
                {!ear && detectedBand && onHighlightBand && (
                  <button
                    type="button"
                    className={`mxBandLinkChip${activeBand === detectedBand ? " isActive" : ""}`}
                    onClick={() =>
                      onHighlightBand(
                        detectedBand,
                        `${answer.summary.slice(0, 34)}`,
                      )
                    }
                  >
                    <span>Soi dải tần liên quan trên phổ Spectrum →</span>
                  </button>
                )}
                <MixCoachResponse
                  responsePanel={responsePanel}
                  answer={answer}
                  blind={blind}
                  busy={busy}
                  cloud={cloud}
                  teacher={teacher}
                  ear={ear}
                  daw={daw}
                  prefs={prefs}
                  question={question}
                  rated={rated}
                  skill={skill}
                  version={version}
                  comparison={comparison}
                  reflection={reflection}
                  guide={guide}
                  chatTicket={chatTicket}
                  submit={submit}
                  setBlind={setBlind}
                  setPrefs={setPrefs}
                  setSelection={setSelection}
                  reset={reset}
                  ask={ask}
                  say={say}
                  record={record}
                  stop={stop}
                />
              </>
            ) : (
              !ear &&
              !busy && (
                <div className="mxTipsStack">
                  <div className="mxTipsSectionHead">
                    <span className="mxSettingsEyebrow studioMono">
                      GỢI Ý CHỈNH FL STUDIO
                    </span>
                    <small>Bấm thẻ để soi phổ</small>
                  </div>

                  <div className="mxTipCards">
                    {MIX_QUICK_TIPS.map((tip) => {
                      const isLit = activeBand === tip.band;
                      return (
                        <button
                          key={tip.id}
                          type="button"
                          className={`calm-subpanel mxTipCard${isLit ? " isLit" : ""}`}
                          onClick={() => {
                            onHighlightBand?.(tip.band, tip.callout);
                            ask(tip.prompt);
                          }}
                        >
                          <div className="mxTipTop">
                            <strong>{tip.title}</strong>
                            <span className="mxTipArrow" aria-hidden="true">
                              →
                            </span>
                          </div>
                          <code className="mxTipParam studioMono">
                            {tip.param}
                          </code>
                        </button>
                      );
                    })}
                  </div>

                  {!file && daw === "FL Studio" && !turns.length && (
                    <div
                      className="mxQuickChips"
                      role="group"
                      aria-label="Bắt đầu với FL Studio"
                    >
                      {flStarters.map(([label, prompt]) => (
                        <button
                          type="button"
                          key={label}
                          className="mxQuickChip"
                          onClick={() => {
                            readOnly(true);
                            void submit(undefined, prompt);
                          }}
                        >
                          {label}
                        </button>
                      ))}
                      <Link className="mxQuickChip isWarm" to="/learn/song">
                        Làm bài nhạc đầu tiên →
                      </Link>
                    </div>
                  )}
                </div>
              )
            )}

            <MixCoachDrawers
              ear={ear}
              blind={blind}
              focus={focus}
              scope={scope}
              epoch={epoch}
              busy={busy}
              file={file}
              data={data}
              knowledge={knowledge}
              genre={genre}
              teacher={teacher}
              prefs={prefs}
              openHistory={openHistory}
              lessons={lessons}
              turns={turns}
              stats={stats}
              meter={meter}
              expanded={expanded}
              version={version}
              aligned={aligned}
              bInput={bInput}
              stop={stop}
              reset={reset}
              setPrefs={setPrefs}
              forget={forget}
              clearTurn={clearTurn}
              resumeLoop={(composition) => {
                clearTurn();
                session.current.conversation = {
                  subject: "compose",
                  composition,
                };
                void submit(undefined, "Quay lại hợp âm");
              }}
              setMeter={setMeter}
              review={review}
              expand={expand}
              removeB={removeB}
              chooseB={choose}
              confirmAligned={confirm}
              submitB={submit}
            />
          </>
        )}
      </div>

      {/* Part 3 (flex-shrink: 0): Natural Bottom Flex Composer — NEVER fixed/absolute */}
      {!ear && composerForm}
    </section>
  );
}
