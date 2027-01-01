import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { MixCoach } from "./MixCoach";
import { MixTransportBar } from "./MixTransportBar";
import { MixSpectrumPanel, type SpectrumBandId } from "./MixSpectrumPanel";
import { MixWaveformPanel } from "./MixWaveformPanel";
import { MixBroadcastMeters } from "./MixBroadcastMeters";
import { MeterBridge } from "./AudioInspector";
import type { Analysis, Lesson, Version } from "./models";
import { request } from "./http";
import "./styles/mixcoach-calm.css";

export function Analyzer({ lessons = [] }: { lessons?: Lesson[] }) {
  const [search] = useSearchParams();
  const navigate = useNavigate();

  const [file, choose] = useState<File>();
  const [src, source] = useState("");
  const [data, set] = useState<Analysis>();
  const [busy, wait] = useState(false);
  const [status, say] = useState("");
  const [start, at] = useState(0);
  const [length, duration] = useState(10);
  const [project, name] = useState("");
  const [version, take] = useState("");
  const [playing, setPlaying] = useState(false);
  const [clock, setClock] = useState(0);
  const [compareRef, setCompareRef] = useState(false);
  const [monoCheck, setMonoCheck] = useState(false);
  const [recentVersions, setRecentVersions] = useState<Version[]>([]);
  const [dragOver, setDragOver] = useState(false);

  const [activeBand, setActiveBand] = useState<SpectrumBandId>("all");
  const [calloutText, setCalloutText] = useState("");
  const historyParam = search.get("history") === "1";
  const [dockTab, setDockTab] = useState<"coach" | "history">(
    historyParam ? "history" : "coach",
  );
  const [focusMode, setFocusMode] = useState(false);

  useEffect(() => {
    if (historyParam) setDockTab("history");
  }, [historyParam]);

  const input = useRef<HTMLInputElement>(null);
  const audio = useRef<HTMLAudioElement>(null);
  const monoGraph = useRef<{
    ctx: AudioContext;
    source: MediaElementAudioSourceNode;
    stereoGain: GainNode;
    monoSum: GainNode;
    monoGain: GainNode;
  } | null>(null);

  useEffect(() => {
    let alive = true;
    request<Version[]>("versions")
      .then((rows) => {
        if (alive) setRecentVersions(rows.slice(0, 8));
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, [status]);

  function clearAttachment() {
    measuring.current?.abort();
    measuring.current = null;
    audio.current?.pause();
    if (input.current) input.current.value = "";
    source("");
    choose(undefined);
    set(undefined);
    at(0);
    duration(10);
    name("");
    take("");
    say("");
    setPlaying(false);
    setClock(0);
    selectRange(false);
    wait(false);
  }

  const [epoch, renew] = useState(0);
  const [custom, selectRange] = useState(false);
  const measuring = useRef<AbortController | null>(null);

  useEffect(
    () => () => {
      measuring.current?.abort();
      if (monoGraph.current) {
        void monoGraph.current.ctx.close().catch(() => {});
        monoGraph.current = null;
      }
    },
    [],
  );

  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    source(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const applyMonoCheck = useCallback((nextMono: boolean) => {
    setMonoCheck(nextMono);
    const el = audio.current;
    if (!el || typeof AudioContext === "undefined") return;
    if (!nextMono && !monoGraph.current) return;
    try {
      if (!monoGraph.current) {
        const ctx = new AudioContext();
        const srcNode = ctx.createMediaElementSource(el);
        const stereoGain = ctx.createGain();
        const monoSum = ctx.createGain();
        monoSum.channelCount = 1;
        monoSum.channelCountMode = "explicit";
        monoSum.channelInterpretation = "speakers";
        const monoGain = ctx.createGain();
        srcNode.connect(stereoGain);
        stereoGain.connect(ctx.destination);
        srcNode.connect(monoSum);
        monoSum.connect(monoGain);
        monoGain.connect(ctx.destination);
        monoGraph.current = {
          ctx,
          source: srcNode,
          stereoGain,
          monoSum,
          monoGain,
        };
      }
      const g = monoGraph.current;
      if (g.ctx.state === "suspended") void g.ctx.resume();
      g.stereoGain.gain.value = nextMono ? 0 : 1;
      g.monoGain.gain.value = nextMono ? 1 : 0;
    } catch {
      // Fallback: visual indicator only when Web Audio graph cannot attach
    }
  }, []);

  async function measure(mode: "full" | "end" | "range" | "save") {
    if (!file) return;
    measuring.current?.abort();
    const abort = new AbortController();
    measuring.current = abort;
    const saving = mode === "save";
    if (!saving) renew((n) => n + 1);
    const query =
      saving && data
        ? data.duration === data.total
          ? ""
          : "&start=" + data.start + "&duration=" + data.duration
        : mode === "end"
          ? "&end=true"
          : mode === "range"
            ? "&start=" + start + "&duration=" + length
            : "";
    wait(true);
    say(saving ? "Đang lưu trên máy…" : "Đang đo trên máy…");
    audio.current?.pause();
    try {
      const response = await fetch("/api/v1/analyze?save=" + saving + query, {
        method: "POST",
        signal: abort.signal,
        headers: {
          "x-classroom": "1",
          "x-project": encodeURIComponent(project),
          "x-version": encodeURIComponent(version),
        },
        body: file,
      });
      if (!response.ok) throw Error();
      const result: Analysis = await response.json();
      if (abort.signal.aborted) return;
      selectRange(false);
      set(result);
      at(result.start);
      duration(result.duration);
      if (audio.current) audio.current.currentTime = result.start;
      setClock(result.start);
      say(saving ? "Đã lưu phiên bản" : "Đã đo đoạn đã chọn");
    } catch {
      if (abort.signal.aborted) return;
      say(
        saving
          ? "Chưa lưu được. Kiểm tra tên và phiên bản trùng."
          : "Không đo được. Kiểm tra định dạng, thời lượng và giới hạn đoạn.",
      );
      if (!saving) set(undefined);
    } finally {
      if (measuring.current === abort) wait(false);
    }
  }

  const play = useCallback(() => {
    if (!audio.current) return;
    window.dispatchEvent(new Event("stopcoach"));
    if (monoGraph.current?.ctx.state === "suspended") {
      void monoGraph.current.ctx.resume();
    }
    if (data) audio.current.currentTime = data.start;
    void audio.current
      .play()
      .catch(() => say("Trình duyệt không phát được định dạng này."));
  }, [data]);

  const stopPlayback = useCallback(() => {
    audio.current?.pause();
    setPlaying(false);
  }, []);

  const handleSeek = useCallback((seconds: number) => {
    if (!audio.current) return;
    const clamped = Math.max(0, seconds);
    audio.current.currentTime = clamped;
    setClock(clamped);
  }, []);

  // Studio keyboard shortcuts (strictly skipped inside inputs/textareas/selects)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT" ||
          target.isContentEditable)
      ) {
        return;
      }

      if (e.code === "Space" && src) {
        e.preventDefault();
        if (playing) stopPlayback();
        else play();
        return;
      }
      const k = e.key.toLowerCase();
      if (k === "a") {
        setCompareRef(false);
      } else if (k === "b") {
        setCompareRef(true);
      } else if (k === "m") {
        applyMonoCheck(!monoCheck);
      } else if (k === "1") {
        setDockTab("coach");
      } else if (k === "2") {
        setDockTab("history");
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [src, playing, play, stopPlayback, applyMonoCheck, monoCheck]);

  function handleFileDrop(e: React.DragEvent) {
    e.preventDefault();
    setDragOver(false);
    if (busy || !input.current) return;
    if (
      e.dataTransfer.files.length !== 1 ||
      !/\.(wav|mp3|flac)$/i.test(e.dataTransfer.files[0].name)
    ) {
      say("Kéo một tệp WAV, MP3 hoặc FLAC vào đây.");
      return;
    }
    input.current.files = e.dataTransfer.files;
    input.current.dispatchEvent(new Event("change", { bubbles: true }));
  }

  const rangeStrip = file ? (
    <div className="mxFileFooterStack">
      <fieldset className="mxRangeInlineBar" disabled={busy}>
        <span className="mxFileMetaTag studioMono">
          {data
            ? `${data.format} · ${data.title}`
            : `${file.name} · ${(file.size / (1024 * 1024)).toFixed(2)} MiB`}
        </span>
        <div className="mxRangeControls">
          <label className="mxInlineField">
            <span>Từ giây</span>
            <input
              type="number"
              min={0}
              step={0.1}
              value={start}
              onChange={(e) => {
                selectRange(true);
                say("Chọn Đo đoạn để dùng mốc mới.");
                renew((n) => n + 1);
                audio.current?.pause();
                set(undefined);
                at(+e.target.value);
              }}
            />
          </label>
          <label className="mxInlineField">
            <span>Độ dài (giây)</span>
            <input
              type="number"
              min={0.5}
              step={0.5}
              value={length}
              onChange={(e) => {
                selectRange(true);
                say("Chọn Đo đoạn để dùng mốc mới.");
                renew((n) => n + 1);
                audio.current?.pause();
                set(undefined);
                duration(+e.target.value);
              }}
            />
          </label>
          <button
            type="button"
            className="mxBtnQuiet"
            onClick={() => measure("range")}
          >
            Đo đoạn
          </button>
          {busy && !status.includes("lưu") && (
            <button
              type="button"
              className="mxBtnQuiet"
              onClick={() => {
                measuring.current?.abort();
                wait(false);
                say("Đã hủy đo");
              }}
            >
              Hủy đo
            </button>
          )}
        </div>
      </fieldset>

      {data && (
        <div className="mxSaveInlineBar">
          <label className="mxInlineField isText">
            <span>Tên dự án</span>
            <input
              value={project}
              maxLength={100}
              placeholder="VD: Beat Pop 108"
              onChange={(e) => name(e.target.value)}
            />
          </label>
          <label className="mxInlineField isText">
            <span>Phiên bản</span>
            <input
              value={version}
              maxLength={100}
              placeholder="VD: v2-eq"
              onChange={(e) => take(e.target.value)}
            />
          </label>
          <button
            type="button"
            className="mxBtnQuiet"
            disabled={busy || !project.trim() || !version.trim()}
            onClick={() => measure("save")}
          >
            Lưu phiên bản
          </button>
          <Link className="mxHistInlineLink" to="/studio/history">
            Lịch sử dự án →
          </Link>
        </div>
      )}

      {status && (
        <p className="mxStatusInline" role="status">
          {status}
        </p>
      )}
    </div>
  ) : (
    <p className="srOnlyStatus" role="status">
      {status}
    </p>
  );

  return (
    <div
      className={"calmMixWorkstation" + (dragOver ? " isDragOver" : "")}
      onDragOver={(e) => {
        e.preventDefault();
        if (!dragOver) setDragOver(true);
      }}
      onDragLeave={(e) => {
        if (e.currentTarget === e.target) setDragOver(false);
      }}
      onDrop={handleFileDrop}
    >
      {/* Hidden native file input & audio element preserving 100% E2E contracts */}
      <input
        className="srOnlyFile"
        aria-label="Chọn âm thanh"
        ref={input}
        type="file"
        accept=".wav,.flac,.mp3"
        onChange={(e) => {
          selectRange(false);
          renew((n) => n + 1);
          audio.current?.pause();
          setPlaying(false);
          setClock(0);
          const f = e.target.files?.[0];
          set(undefined);
          source("");
          choose(undefined);
          at(0);
          duration(10);
          say("");
          if (f && f.size <= 96 * 1024 * 1024 && f.size) choose(f);
          else say("Tệp trống hoặc quá 96 MiB.");
        }}
      />
      {src && (
        <audio
          ref={audio}
          src={src}
          preload="metadata"
          onPlay={() => setPlaying(true)}
          onPause={() => setPlaying(false)}
          onEnded={() => setPlaying(false)}
          onTimeUpdate={(e) => {
            const t = e.currentTarget.currentTime;
            setClock(t);
            if (data && t >= data.start + data.duration) {
              e.currentTarget.pause();
            }
          }}
        />
      )}

      {/* 1. Compact Frosted Transport & File Bar (50px) */}
      <MixTransportBar
        file={file}
        src={src}
        data={data}
        busy={busy}
        playing={playing}
        clock={clock}
        compareRef={compareRef}
        monoCheck={monoCheck}
        recentVersions={recentVersions}
        onPickFile={() => input.current?.click()}
        onSelectRecent={(id) => navigate("/studio/history?b=" + id)}
        onPlay={play}
        onStop={stopPlayback}
        onChangeCompare={setCompareRef}
        onToggleMono={() => applyMonoCheck(!monoCheck)}
        onMeasureEnd={() => void measure("end")}
        onMeasurePrimary={() =>
          file ? void measure("full") : input.current?.click()
        }
      />

      {/* 2. Locked 100vh 2-Column Split Workspace (Left Measure Stage + Right AI MixCoach Dock) */}
      <div className={"mxMainGrid" + (focusMode ? " isFocus" : "")}>
        <div className="mxMeasureStage">
          {/* Tier 1 (flex: 1.28): Log Spectrum EQ (20Hz-20kHz) + unified drop overlay */}
          <MixSpectrumPanel
            file={file}
            data={data}
            busy={busy}
            playing={playing}
            compareRef={compareRef}
            dragOver={dragOver}
            activeBand={activeBand}
            calloutText={calloutText}
            onSelectBand={(b) => {
              setActiveBand(b);
              setCalloutText("");
            }}
            onPickFile={() => input.current?.click()}
            rangeStrip={rangeStrip}
          />

          {/* Tier 2 (flex: 0.68): 60fps Click-to-Seek Waveform */}
          <MixWaveformPanel
            data={data}
            file={file}
            playing={playing}
            audioRef={audio}
            onSeek={handleSeek}
          />

          {/* Tier 3 (flex-shrink: 0): 4 Horizontal Broadcast Meters */}
          <MixBroadcastMeters metrics={data?.metrics} monoCheck={monoCheck} />
        </div>

        {/* Fixed Right Column (392px -> 500px in Focus mode) */}
        <aside className="mxCoachCol" hidden={busy || custom}>
          <MixCoach
            lessons={lessons}
            openHistory={historyParam}
            dockTab={dockTab}
            onChangeDockTab={setDockTab}
            focus={focusMode}
            onToggleFocus={setFocusMode}
            activeBand={activeBand}
            onHighlightBand={(band, callout) => {
              setActiveBand(band);
              setCalloutText(callout ?? "");
            }}
            recentVersions={recentVersions}
            epoch={epoch}
            clearAttachment={clearAttachment}
            file={file}
            data={data}
            stop={stopPlayback}
          />
        </aside>
      </div>
    </div>
  );
}

export function History({ latest = false }: { latest?: boolean }) {
  const [items, set] = useState<Version[]>(),
    [params, change] = useSearchParams(),
    [error, fail] = useState(false);
  function load() {
    request<Version[]>("versions")
      .then(set)
      .catch(() => fail(true));
  }
  useEffect(load, []);
  if (!items)
    return error ? <button onClick={load}>Thử tải lại lịch sử</button> : null;
  const b = items.find((i) => i.id === Number(params.get("b"))) || items[0];
  if (latest)
    return b ? (
      <Link className="row" to={"/studio/history?b=" + b.id}>
        Bản xuất gần nhất · {b.project} / {b.version}
      </Link>
    ) : null;
  const options = items.filter(
    (i) => i.id !== b?.id && i.project === b?.project,
  );
  const a = options.find((i) => i.id === Number(params.get("a")));
  return (
    <>
      <Link to="/studio">← Studio</Link>
      <h1>Lịch sử dự án</h1>
      {!b ? (
        <Link to="/studio/analyze">Chưa có phiên bản. Đo tệp đầu tiên →</Link>
      ) : (
        <>
          <label>
            Bản B
            <select
              value={b.id}
              onChange={(e) => change({ b: e.target.value })}
            >
              {items.map((i) => (
                <option key={i.id} value={i.id}>
                  {i.project} / {i.version}
                </option>
              ))}
            </select>
          </label>
          <label>
            So với A
            <select
              value={a?.id || ""}
              onChange={(e) => change({ b: String(b.id), a: e.target.value })}
            >
              <option value="">Chỉ xem bản B</option>
              {options.map((i) => (
                <option key={i.id} value={i.id}>
                  {i.version}
                </option>
              ))}
            </select>
          </label>
          <p>
            {b.saved} UTC · Δ là B trừ A. Chỉ so cùng vùng và nguồn. Cân mức rồi
            nghe lại trước khi nhận xét.
          </p>
          <MeterBridge values={b.metrics} before={a?.metrics} />
        </>
      )}
    </>
  );
}
