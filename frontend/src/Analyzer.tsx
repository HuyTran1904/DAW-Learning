import { useEffect, useState, useRef } from "react";
import { MixCoach } from "./MixCoach";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import type { Analysis, Version, Lesson } from "./models";
import { request } from "./http";
import {
  MeterBridge,
  AudioCharts,
  StandbyInspectorShell,
} from "./AudioInspector";
import "./styles/mix-calm.css";

function formatClock(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) return "00:00.0";
  const mins = Math.floor(seconds / 60);
  const secs = seconds - mins * 60;
  return `${String(mins).padStart(2, "0")}:${secs < 10 ? "0" : ""}${secs.toFixed(1)}`;
}

export function Analyzer({ lessons = [] }: { lessons?: Lesson[] }) {
  const [search] = useSearchParams();
  const navigate = useNavigate();
  const [file, choose] = useState<File>(),
    [src, source] = useState(""),
    [data, set] = useState<Analysis>(),
    [busy, wait] = useState(false),
    [status, say] = useState("");
  const [start, at] = useState(0),
    [length, duration] = useState(10),
    [project, name] = useState(""),
    [version, take] = useState("");
  const [playing, setPlaying] = useState(false);
  const [clock, setClock] = useState(0);
  const [compareRef, setCompareRef] = useState(false);
  const [monoCheck, setMonoCheck] = useState(false);
  const [recentVersions, setRecentVersions] = useState<Version[]>([]);
  const [dragOver, setDragOver] = useState(false);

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

  function applyMonoCheck(nextMono: boolean) {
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
        monoGraph.current = { ctx, source: srcNode, stereoGain, monoSum, monoGain };
      }
      const g = monoGraph.current;
      if (g.ctx.state === "suspended") void g.ctx.resume();
      g.stereoGain.gain.value = nextMono ? 0 : 1;
      g.monoGain.gain.value = nextMono ? 1 : 0;
    } catch {
      // Fallback: visual indicator only when Web Audio graph cannot attach
    }
  }

  async function measure(mode: "full" | "end" | "range" | "save") {
    if (!file) return;
    measuring.current?.abort();
    const abort = new AbortController();
    measuring.current = abort;
    renew((n) => n + 1);
    const saving = mode === "save";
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

  function play() {
    if (!audio.current) return;
    window.dispatchEvent(new Event("stopcoach"));
    if (monoGraph.current?.ctx.state === "suspended") {
      void monoGraph.current.ctx.resume();
    }
    if (data) audio.current.currentTime = data.start;
    void audio.current
      .play()
      .catch(() => say("Trình duyệt không phát được định dạng này."));
  }

  function stopPlayback() {
    audio.current?.pause();
    setPlaying(false);
  }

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

  const playProgress =
    data && data.duration > 0 && playing
      ? Math.max(0, Math.min(1, (clock - data.start) / data.duration))
      : -1;

  return (
    <div
      className={"calmMixWorkspace" + (dragOver ? " isDragOver" : "")}
      onDragOver={(e) => {
        e.preventDefault();
        if (!dragOver) setDragOver(true);
      }}
      onDragLeave={(e) => {
        if (e.currentTarget === e.target) setDragOver(false);
      }}
      onDrop={handleFileDrop}
    >
      {/* Hidden native file input & audio engine (preserves 100% E2E & playback contracts) */}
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

      {/* 1. Compact Top Transport & File Bar (~52px) */}
      <header className="calmMixTransportBar">
        <div className="calmTransportLeft">
          <Link className="calmBackBtn" to="/studio">
            ← Studio
          </Link>
          <button
            type="button"
            className="calmFilePickBtn"
            disabled={busy}
            onClick={() => input.current?.click()}
          >
            <span>{file ? file.name.slice(0, 24) : "Chọn tệp WAV / MP3"}</span>
          </button>
          {recentVersions.length > 0 && (
            <select
              className="calmRecentSelect"
              aria-label="Bản đã lưu gần đây"
              defaultValue=""
              onChange={(e) => {
                if (e.target.value)
                  navigate("/studio/history?b=" + e.target.value);
              }}
            >
              <option value="">Bản gần đây ({recentVersions.length})</option>
              {recentVersions.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.project} / {v.version}
                </option>
              ))}
            </select>
          )}
        </div>

        <div className="calmTransportCenter">
          <button
            type="button"
            className={"calmTransportBtn" + (playing ? " isPlaying" : "")}
            disabled={!src || (!data && !file)}
            onClick={playing ? stopPlayback : play}
          >
            {data ? "Nghe đoạn đã đo" : playing ? "Đang phát" : "▶ Phát"}
          </button>
          <button
            type="button"
            className="calmTransportBtn"
            disabled={!src}
            onClick={stopPlayback}
          >
            Dừng
          </button>

          <div
            className="calmCompareToggle"
            role="group"
            aria-label="So sánh bản phối"
          >
            <button
              type="button"
              aria-pressed={!compareRef}
              onClick={() => setCompareRef(false)}
            >
              Bản của tôi
            </button>
            <button
              type="button"
              aria-pressed={compareRef}
              onClick={() => setCompareRef(true)}
            >
              Tham chiếu
            </button>
          </div>

          <button
            type="button"
            className={"calmMonoBtn" + (monoCheck ? " isActive" : "")}
            aria-pressed={monoCheck}
            onClick={() => applyMonoCheck(!monoCheck)}
          >
            Mono Check
          </button>

          <span className="calmTimeReadout studioMono" aria-hidden="true">
            {formatClock(clock)} /{" "}
            {data ? formatClock(data.total) : "00:00.0"}
          </span>
        </div>

        <div className="calmTransportRight">
          {file && (
            <button
              type="button"
              className="calmSecondaryBtn"
              disabled={busy}
              onClick={() => measure("end")}
            >
              Đo 10 giây cuối
            </button>
          )}
          <button
            type="button"
            className="calmPrimaryCta"
            disabled={busy}
            onClick={() =>
              file ? void measure("full") : input.current?.click()
            }
          >
            {busy ? "Đang phân tích…" : file ? "Đo âm thanh" : "Phân tích"}
          </button>
        </div>
      </header>

      {/* 2. Locked 2-Column Pro-Audio Workspace (~65% Stage + 360px AI MixCoach Dock) */}
      <div className="calmMixGrid">
        <div className="calmMeasureStage">
          {/* Inline status / drop & range sub-strip */}
          {!file ? (
            <div
              className="calmDropBanner"
              role="button"
              tabIndex={0}
              onClick={() => input.current?.click()}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  input.current?.click();
                }
              }}
            >
              <div>
                <strong>Kéo thả tệp WAV, FLAC hoặc MP3 vào đây</strong>
                <small>
                  Tối đa 96 MiB · 300s · Xử lý DSP 100% cục bộ trên máy
                </small>
              </div>
              <span className="calmDropHintPill">Chọn tệp</span>
            </div>
          ) : (
            <fieldset className="calmRangeStrip" disabled={busy}>
              <span className="calmFileTag studioMono">
                {data
                  ? `${data.format} · ${data.start.toFixed(3)}–${(data.start + data.duration).toFixed(3)} s / ${data.total.toFixed(3)} s`
                  : `${file.name} · ${(file.size / (1024 * 1024)).toFixed(2)} MiB`}
              </span>
              <div className="calmRangeInputs">
                <label>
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
                <label>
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
                  className="calmSecondaryBtn"
                  onClick={() => measure("range")}
                >
                  Đo đoạn
                </button>
              </div>
            </fieldset>
          )}

          {status ? (
            <div className="calmStatusRow">
              <p className="analyzeStatusBanner" role="status">
                {status}
              </p>
              {busy && !status.includes("lưu") && (
                <button
                  type="button"
                  className="calmSecondaryBtn"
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
          ) : (
            <p className="srOnlyStatus" role="status">
              {status}
            </p>
          )}

          {/* Centerpiece: Spectrum EQ + Waveform + 1-Row Meter Strip */}
          {data ? (
            <>
              <AudioCharts
                data={data}
                playProgress={playProgress}
                showReference={compareRef}
              />
              <MeterBridge values={data.metrics} compactLabels />
              <div className="calmAnalysisBottomRow">
                <section className="calmSummaryCard">
                  <div className="calmCardEyebrow">TÓM TẮT TÍN HIỆU</div>
                  <h3>{data.title}</h3>
                  <p>{data.evidence}</p>
                  <p className="calmActionHint">{data.action}</p>
                  <small>
                    {data.limitation} · {data.loudness} LUFS của một đoạn không
                    đại diện toàn bài.
                  </small>
                </section>

                <section className="calmSaveCard">
                  <div className="saveCardHead">
                    <h3>Lưu số đo phiên bản</h3>
                    <Link to="/studio/history">Lịch sử dự án →</Link>
                  </div>
                  <p>
                    Chỉ lưu tên và số đo cục bộ để so sánh trước/sau. Không lưu
                    tệp âm thanh.
                  </p>
                  <div className="saveVersionRow">
                    <label>
                      Tên dự án
                      <input
                        value={project}
                        maxLength={100}
                        placeholder="VD: Beat Pop 108"
                        onChange={(e) => name(e.target.value)}
                      />
                    </label>
                    <label>
                      Phiên bản
                      <input
                        value={version}
                        maxLength={100}
                        placeholder="VD: v2-eq"
                        onChange={(e) => take(e.target.value)}
                      />
                    </label>
                    <button
                      type="button"
                      className="calmSecondaryBtn"
                      disabled={busy || !project.trim() || !version.trim()}
                      onClick={() => measure("save")}
                    >
                      Lưu phiên bản
                    </button>
                  </div>
                </section>
              </div>
            </>
          ) : (
            <StandbyInspectorShell
              showReference={compareRef}
              status={
                !file
                  ? "Chọn tệp WAV/FLAC/MP3 để đo LUFS, True/Sample Peak và phổ Welch."
                  : busy
                    ? "Đang đo phổ trên máy…"
                    : "Bấm Đo âm thanh trên thanh công cụ để xem phổ tần và số đo."
              }
            />
          )}
        </div>

        {/* Fixed Right AI MixCoach Dock (~360px) */}
        <aside className="calmCoachDockCol" hidden={busy || custom}>
          <MixCoach
            lessons={lessons}
            openHistory={search.get("history") === "1"}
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
