import { useCallback, useEffect, useRef, useState } from "react";
import { claimPlayback, observePlayback } from "./playbackFocus";
import { request } from "./http";
import type { Cue, Log, Pair, Trial } from "./models";
import { CompareSubNav } from "./CompareSubNav";
import {
  CompareDualDecksCard,
  type DeckPreview,
} from "./CompareDualDecksCard";
import {
  CompareListeningCard,
  type CompareMode,
  type CompareSource,
} from "./CompareListeningCard";
import { CompareHistoryDrawer } from "./CompareHistoryDrawer";
import "./styles/compare-calm.css";

type Buffers = { A: AudioBuffer; B: AudioBuffer };

/** Compute lightweight visual waveform peaks & approximate RMS/LUFS locally from decoded buffer */
function extractPreview(buf: AudioBuffer): DeckPreview {
  const ch0 = buf.getChannelData(0);
  const ch1 = buf.numberOfChannels > 1 ? buf.getChannelData(1) : ch0;
  const len = ch0.length;
  const bins = 96;
  const step = Math.max(1, Math.floor(len / bins));
  const peaks: number[] = [];
  let sumSq = 0;
  let maxPeak = 0.001;

  for (let i = 0; i < bins; i++) {
    const s = i * step;
    const e = Math.min(len, s + step);
    let localPeak = 0;
    const stride = Math.max(1, Math.floor((e - s) / 128));
    for (let j = s; j < e; j += stride) {
      const m = Math.max(Math.abs(ch0[j]), Math.abs(ch1[j]));
      if (m > localPeak) localPeak = m;
    }
    if (localPeak > maxPeak) maxPeak = localPeak;
    peaks.push(localPeak);
  }

  const sampleStride = Math.max(1, Math.floor(len / 24000));
  let count = 0;
  for (let j = 0; j < len; j += sampleStride) {
    const v = 0.5 * (ch0[j] * ch0[j] + ch1[j] * ch1[j]);
    sumSq += v;
    count++;
  }
  const rms = Math.sqrt(sumSq / Math.max(1, count));
  const lufs = rms > 1e-6 ? 20 * Math.log10(rms) : null;

  return {
    peaks: peaks.map((p) => p / maxPeak),
    duration: buf.duration,
    lufs,
  };
}

export function Compare() {
  const [files, setFiles] = useState<(File | undefined)[]>([
    undefined,
    undefined,
  ]);
  const [previews, setPreviews] = useState<(DeckPreview | undefined)[]>([
    undefined,
    undefined,
  ]);
  const [startA, setStartA] = useState(0);
  const [startB, setStartB] = useState(0);
  const [loopLength, setLoopLength] = useState(2);
  const [metric, setMetric] = useState<Trial["metric"]>("rms");
  const [matchLoudness, setMatchLoudness] = useState(true);

  const [mode, setMode] = useState<CompareMode>("ab");
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);

  const [log, setLog] = useState<Log[]>([]);
  const [cue, setCue] = useState<Cue | null>(null);
  const [hasBuffers, setHasBuffers] = useState(false);
  const [needsPrepare, setNeedsPrepare] = useState(false);
  const [trial, setTrial] = useState<Trial>();
  const [heard, setHeard] = useState<CompareSource[]>([]);
  const [active, setActive] = useState<CompareSource>();
  const [score, setScore] = useState<number>();
  const [lastFeedback, setLastFeedback] = useState<{
    ok: boolean;
    text: string;
    key: number;
  } | null>(null);

  // Seamless dual-source crossfade engine refs (zero-click setTargetAtTime)
  const ctxRef = useRef<AudioContext | null>(null);
  const buffersRef = useRef<Buffers | null>(null);
  const playbackRef = useRef<{
    srcA: AudioBufferSourceNode;
    srcB: AudioBufferSourceNode;
    gainA: GainNode;
    gainB: GainNode;
    startedAt: number;
    duration: number;
  } | null>(null);
  const focusHandle = useRef<object | null>(null);
  const rafRef = useRef(0);
  const playProgressRef = useRef(0);
  const progressFillRef = useRef<HTMLSpanElement | null>(null);
  const clockTextRef = useRef<HTMLSpanElement | null>(null);

  const isBlindActive = Boolean(trial && trial.choices.length < 8);

  const refreshLog = useCallback(() => {
    request<Log[]>("abx")
      .then(setLog)
      .catch(() => setStatus("Không đọc được lịch sử"));
  }, []);

  const stop = useCallback(() => {
    cancelAnimationFrame(rafRef.current);
    rafRef.current = 0;
    const pb = playbackRef.current;
    if (pb) {
      try {
        pb.srcA.stop();
        pb.srcB.stop();
      } catch {
        // Ignore already-stopped source nodes
      }
      pb.srcA.disconnect();
      pb.srcB.disconnect();
      pb.gainA.disconnect();
      pb.gainB.disconnect();
      playbackRef.current = null;
    }
    focusHandle.current = null;
    playProgressRef.current = 0;
    if (progressFillRef.current) progressFillRef.current.style.width = "0%";
    if (clockTextRef.current) clockTextRef.current.textContent = "0.00";
    setActive(undefined);
  }, []);

  useEffect(() => {
    refreshLog();
    const release = observePlayback(focusHandle, stop);
    window.addEventListener("blur", stop);
    return () => {
      release();
      window.removeEventListener("blur", stop);
      stop();
      void ctxRef.current?.close();
    };
  }, [refreshLog, stop]);

  // Decode single deck preview locally when user picks a file
  const handleSelectFile = useCallback(
    (slot: 0 | 1, file?: File) => {
      stop();
      setHasBuffers(false);
      setNeedsPrepare(true);
      setCue(null);
      setTrial(undefined);
      setScore(undefined);
      setLastFeedback(null);
      setStatus("");

      setFiles((prev) => {
        const next = [...prev];
        next[slot] = file;
        return next;
      });
      setPreviews((prev) => {
        const next = [...prev];
        next[slot] = undefined;
        return next;
      });

      if (!file || typeof AudioContext === "undefined") return;
      void file
        .arrayBuffer()
        .then(async (arr) => {
          const audio = (ctxRef.current ??= new AudioContext());
          const decoded = await audio.decodeAudioData(arr.slice(0));
          setPreviews((prev) => {
            const next = [...prev];
            next[slot] = extractPreview(decoded);
            return next;
          });
        })
        .catch(() => {
          // Preview waveform is optional; server /api/v1/pair still decodes FLAC/WAV/MP3
        });
    },
    [stop],
  );

  // Prepare paired buffers via backend /api/v1/pair
  const preparePair = useCallback(
    async (
      targetFiles: (File | undefined)[],
      options: {
        startBlind: boolean;
        aStart?: number;
        bStart?: number;
        len?: number;
        match?: boolean;
      },
    ): Promise<boolean> => {
      const [a, b] = targetFiles;
      if (
        !a ||
        !b ||
        ![a, b].every((f) => f.size > 0 && f.size <= 96 * 1024 * 1024)
      ) {
        setStatus("Chọn hai tệp hợp lệ, tối đa 96 MiB mỗi tệp.");
        return false;
      }
      setBusy(true);
      stop();
      setScore(undefined);
      setHeard([]);
      setLastFeedback(null);
      setStatus("Đang chuẩn bị đoạn nghe…");
      try {
        const audio = (ctxRef.current ??= new AudioContext());
        await audio.resume();
        const params = new URLSearchParams({
          split: String(a.size),
          a: String(options.aStart ?? startA),
          b: String(options.bStart ?? startB),
          length: String(options.len ?? loopLength),
          match: String(options.match ?? matchLoudness),
        });
        const r = await fetch("/api/v1/pair?" + params, {
          method: "POST",
          headers: { "x-classroom": "1" },
          body: new Blob([a, b]),
        });
        if (!r.ok) throw Error();
        const pair: Pair = await r.json();
        const decode = (s: string) =>
          audio.decodeAudioData(
            Uint8Array.from(atob(s), (x) => x.charCodeAt(0)).buffer,
          );
        const [bufA, bufB] = await Promise.all([
          decode(pair.a),
          decode(pair.b),
        ]);
        buffersRef.current = { A: bufA, B: bufB };
        setCue(pair.cue);
        setHasBuffers(true);
        setNeedsPrepare(false);

        if (options.startBlind) {
          setDrawerOpen(false);
          setMode("abx");
          window.scrollTo(0, 0);
          setTrial({
            metric,
            cue: pair.cue,
            token: crypto.randomUUID(),
            choices: [],
            actual: Array.from(
              crypto.getRandomValues(new Uint8Array(8)),
              (v) => (v % 2 ? "A" : "B"),
            ),
          });
        }
        setStatus("");
        return true;
      } catch {
        setStatus("Không mở được cặp. Chọn đoạn 0,5–8 giây nằm trong cả hai tệp.");
        return false;
      } finally {
        setBusy(false);
      }
    },
    [loopLength, matchLoudness, metric, startA, startB, stop],
  );

  // Seamless gapless playback with 15ms setTargetAtTime crossfade between A / B / X
  const playSource = useCallback(
    (source: CompareSource) => {
      const audio = ctxRef.current;
      const bufs = buffersRef.current;
      if (!audio || !bufs) return;

      const resolvedLetter: "A" | "B" =
        source === "X"
          ? trial
            ? trial.actual[Math.min(trial.choices.length, trial.actual.length - 1)]
            : "A"
          : source;

      void audio.resume().catch(() => {
        stop();
        setStatus("Kiểm tra thiết bị và bấm nghe lại.");
      });

      const now = audio.currentTime;
      const duration = Math.max(
        0.5,
        trial?.cue.duration ?? cue?.duration ?? bufs.A.duration,
      );

      // If dual-deck loop is already running, smoothly crossfade gain with zero gap!
      if (playbackRef.current) {
        const pb = playbackRef.current;
        pb.gainA.gain.setTargetAtTime(resolvedLetter === "A" ? 1 : 0, now, 0.015);
        pb.gainB.gain.setTargetAtTime(resolvedLetter === "B" ? 1 : 0, now, 0.015);
        setActive(source);
        setHeard((prev) => (prev.includes(source) ? prev : [...prev, source]));
        return;
      }

      const token = {};
      focusHandle.current = token;
      claimPlayback(focusHandle);

      const srcA = audio.createBufferSource();
      const srcB = audio.createBufferSource();
      srcA.buffer = bufs.A;
      srcB.buffer = bufs.B;
      srcA.loop = true;
      srcB.loop = true;

      const gainA = audio.createGain();
      const gainB = audio.createGain();
      gainA.gain.setValueAtTime(resolvedLetter === "A" ? 1 : 0, now);
      gainB.gain.setValueAtTime(resolvedLetter === "B" ? 1 : 0, now);

      srcA.connect(gainA);
      srcB.connect(gainB);
      gainA.connect(audio.destination);
      gainB.connect(audio.destination);

      srcA.start(now, 0);
      srcB.start(now, 0);

      playbackRef.current = {
        srcA,
        srcB,
        gainA,
        gainB,
        startedAt: now,
        duration,
      };
      setActive(source);
      setHeard((prev) => (prev.includes(source) ? prev : [...prev, source]));

      const tick = () => {
        const pb = playbackRef.current;
        const c = ctxRef.current;
        if (!pb || !c) return;
        const elapsed = (c.currentTime - pb.startedAt) % pb.duration;
        const ratio = Math.max(0, Math.min(1, elapsed / pb.duration));
        playProgressRef.current = ratio;
        if (progressFillRef.current) {
          progressFillRef.current.style.width = `${(ratio * 100).toFixed(1)}%`;
        }
        if (clockTextRef.current) {
          clockTextRef.current.textContent = elapsed.toFixed(2);
        }
        rafRef.current = requestAnimationFrame(tick);
      };
      cancelAnimationFrame(rafRef.current);
      rafRef.current = requestAnimationFrame(tick);
    },
    [cue, stop, trial],
  );

  // Load built-in sample A/B pair (1-click instant listening)
  const loadSamplePair = useCallback(async () => {
    if (busy || isBlindActive) return;
    setBusy(true);
    stop();
    setStatus("Đang nạp cặp mẫu A/B cục bộ…");
    try {
      const [resA, resB] = await Promise.all([
        fetch("/api/v1/lessons/pulse/audio", { headers: { "x-classroom": "1" } }),
        fetch("/api/v1/lessons/signal_flow/audio", {
          headers: { "x-classroom": "1" },
        }),
      ]);
      if (!resA.ok || !resB.ok) throw Error();
      const [blobA, blobB] = await Promise.all([resA.blob(), resB.blob()]);
      const sampleA = new File([blobA], "sample-a-pulse.wav", {
        type: "audio/wav",
      });
      const sampleB = new File([blobB], "sample-b-signal.wav", {
        type: "audio/wav",
      });
      const pairFiles: (File | undefined)[] = [sampleA, sampleB];
      setFiles(pairFiles);
      setStartA(0);
      setStartB(0);
      setTrial(undefined);
      setScore(undefined);

      const audio = (ctxRef.current ??= new AudioContext());
      const [arrA, arrB] = await Promise.all([
        sampleA.arrayBuffer(),
        sampleB.arrayBuffer(),
      ]);
      const [decA, decB] = await Promise.all([
        audio.decodeAudioData(arrA),
        audio.decodeAudioData(arrB),
      ]);
      setPreviews([extractPreview(decA), extractPreview(decB)]);

      const ok = await preparePair(pairFiles, {
        startBlind: mode === "abx",
        aStart: 0,
        bStart: 0,
        len: loopLength,
        match: matchLoudness,
      });
      if (ok && mode === "ab") {
        playSource("A");
      }
    } catch {
      setStatus("Không nạp được cặp mẫu A/B.");
    } finally {
      setBusy(false);
    }
  }, [
    busy,
    isBlindActive,
    loopLength,
    matchLoudness,
    mode,
    playSource,
    preparePair,
    stop,
  ]);

  const saveTrial = useCallback(
    async (t: Trial) => {
      setBusy(true);
      try {
        setScore(await request<number>("abx", "POST", t));
        setStatus("Đã lưu phiên nghe");
        refreshLog();
      } catch {
        setStatus("Chưa lưu được kết quả. Thử lại.");
      } finally {
        setBusy(false);
      }
    },
    [refreshLog],
  );

  const answerBlind = useCallback(
    (choice: "A" | "B") => {
      if (!trial || heard.length < 3) return;
      const expected = trial.actual[trial.choices.length];
      stop();
      setHeard([]);
      const next: Trial = { ...trial, choices: [...trial.choices, choice] };
      setTrial(next);
      if (next.choices.length < 8) {
        setLastFeedback({
          ok: choice === expected,
          text: `Đã ghi nhận lượt ${next.choices.length}/8 — sang lượt tiếp theo.`,
          key: Date.now(),
        });
      } else {
        setLastFeedback(null);
        void saveTrial(next);
      }
    },
    [heard.length, saveTrial, stop, trial],
  );

  const importCsv = useCallback(
    async (file: File) => {
      try {
        if (file.size > 8192) throw Error();
        const r = await fetch("/api/v1/abx/import", {
          method: "POST",
          headers: { "x-classroom": "1" },
          body: file,
        });
        if (!r.ok) throw Error();
        setStatus(
          (await r.json())
            ? "Đã nhập phiên nghe"
            : "Phiên đã có trong lịch sử",
        );
        refreshLog();
      } catch {
        setStatus("CSV cần đủ 8 lượt hợp lệ và tối đa 8 KiB.");
      }
    },
    [refreshLog],
  );

  const handlePrimaryPlay = useCallback(async () => {
    if (active) {
      stop();
      return;
    }
    if (!files[0] || !files[1]) {
      await loadSamplePair();
      return;
    }
    if (!hasBuffers || needsPrepare) {
      const ok = await preparePair(files, { startBlind: mode === "abx" });
      if (ok) playSource("A");
      return;
    }
    playSource("A");
  }, [
    active,
    files,
    hasBuffers,
    loadSamplePair,
    mode,
    needsPrepare,
    playSource,
    preparePair,
    stop,
  ]);

  const handlePadClick = useCallback(
    async (source: CompareSource) => {
      if (isBlindActive) {
        playSource(source);
        return;
      }
      if (!files[0] || !files[1]) {
        await loadSamplePair();
        return;
      }
      if (!hasBuffers || needsPrepare) {
        const ok = await preparePair(files, { startBlind: mode === "abx" });
        if (ok) playSource(source);
        return;
      }
      playSource(source);
    },
    [
      files,
      hasBuffers,
      isBlindActive,
      loadSamplePair,
      mode,
      needsPrepare,
      playSource,
      preparePair,
    ],
  );

  const handleToggleLoudness = useCallback(() => {
    const next = !matchLoudness;
    setMatchLoudness(next);
    if (files[0] && files[1] && !isBlindActive) {
      setNeedsPrepare(true);
      if (hasBuffers) {
        void preparePair(files, { startBlind: false, match: next });
      }
    }
  }, [files, hasBuffers, isBlindActive, matchLoudness, preparePair]);

  const handleChangeStart = useCallback(
    (slot: 0 | 1, val: number) => {
      if (slot === 0) setStartA(val);
      else setStartB(val);
      if (files[0] && files[1]) setNeedsPrepare(true);
    },
    [files],
  );

  const handleChangeLoopLength = useCallback(
    (sec: number) => {
      setLoopLength(sec);
      if (files[0] && files[1]) setNeedsPrepare(true);
    },
    [files],
  );

  // Studio keyboard shortcuts (strictly skipped inside <input>/<select>/<textarea>)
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

      if (e.code === "Space") {
        e.preventDefault();
        if (active) stop();
        else void handlePrimaryPlay();
        return;
      }
      if (e.key === "Tab" && !isBlindActive && hasBuffers) {
        e.preventDefault();
        playSource(active === "A" ? "B" : "A");
        return;
      }
      if (e.key === "1") {
        void handlePadClick("A");
      } else if (e.key === "2") {
        void handlePadClick("B");
      } else if (e.key === "3" && (mode === "abx" || isBlindActive)) {
        void handlePadClick("X");
      } else if (isBlindActive && heard.length >= 3 && e.key.toLowerCase() === "a") {
        answerBlind("A");
      } else if (isBlindActive && heard.length >= 3 && e.key.toLowerCase() === "b") {
        answerBlind("B");
      } else if (e.key.toLowerCase() === "l" && !isBlindActive) {
        handleToggleLoudness();
      } else if (e.key.toLowerCase() === "h" && !isBlindActive) {
        setDrawerOpen((v) => !v);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [
    active,
    answerBlind,
    handlePadClick,
    handlePrimaryPlay,
    handleToggleLoudness,
    hasBuffers,
    heard.length,
    isBlindActive,
    mode,
    playSource,
    stop,
  ]);

  // Real gain compensation delta in dB (from backend cue or local RMS preview)
  const compDb: number | null = cue
    ? cue.gain_b > 0 && cue.gain_a > 0
      ? 20 * Math.log10(cue.gain_b / cue.gain_a)
      : 0
    : previews[0]?.lufs != null && previews[1]?.lufs != null
      ? previews[0].lufs - previews[1].lufs
      : null;

  const latestSavedLog = trial
    ? log.find((entry) => entry.token === trial.token) ?? log[0]
    : undefined;

  return (
    <div className="calmCompareWorkstation">
      {/* 1. Unified Studio Sub-Nav (52px) */}
      <CompareSubNav
        historyCount={log.length}
        busy={busy}
        blindLocked={isBlindActive}
        onLoadSamplePair={() => void loadSamplePair()}
        onOpenHistory={() => setDrawerOpen(true)}
      />

      {/* 2. Spacious Centered 2-Card Stage (max-width: 940px, locked 100vh) */}
      <div className="cmpStageViewport">
        <div className="cmpCenterStage">
          {/* Card 1: Dual A/B Decks + Settings Strip (Hidden during active blind test for zero visual/filename leak) */}
          {!isBlindActive && (
            <CompareDualDecksCard
              fileA={files[0]}
              fileB={files[1]}
              previewA={previews[0]}
              previewB={previews[1]}
              startA={startA}
              startB={startB}
              loopLength={loopLength}
              metric={metric}
              matchLoudness={matchLoudness}
              compDb={compDb}
              busy={busy}
              playingSource={active}
              playProgressRef={playProgressRef}
              onSelectFile={handleSelectFile}
              onChangeStart={handleChangeStart}
              onChangeLoopLength={handleChangeLoopLength}
              onChangeMetric={setMetric}
              onToggleMatch={handleToggleLoudness}
            />
          )}

          {/* Card 2: Live Listening Console (Quick A/B vs Blind ABX) */}
          <CompareListeningCard
            mode={mode}
            onChangeMode={(next) => {
              if (!isBlindActive) setMode(next);
            }}
            fileA={files[0]}
            fileB={files[1]}
            startA={startA}
            startB={startB}
            loopLength={loopLength}
            hasPreparedBuffers={hasBuffers}
            needsPrepare={needsPrepare}
            busy={busy}
            active={active}
            heard={heard}
            trial={trial}
            score={score}
            latestSavedLog={latestSavedLog}
            lastFeedback={lastFeedback}
            progressFillRef={progressFillRef}
            clockTextRef={clockTextRef}
            onPrimaryAction={() => void handlePrimaryPlay()}
            onPrepareBlind={() =>
              void preparePair(files, { startBlind: true })
            }
            onPlaySource={(s) => void handlePadClick(s)}
            onStop={stop}
            onAnswerBlind={answerBlind}
            onRetrySave={() => {
              if (trial) void saveTrial(trial);
            }}
            onResetPair={() => {
              stop();
              buffersRef.current = null;
              setHasBuffers(false);
              setNeedsPrepare(false);
              setCue(null);
              setTrial(undefined);
              setScore(undefined);
              setFiles([undefined, undefined]);
              setPreviews([undefined, undefined]);
              setStatus("");
              setLastFeedback(null);
            }}
          />

          <p
            className={`cmpStatusLine${status ? " isVisible" : ""}`}
            role="status"
            aria-live="polite"
          >
            {status}
          </p>
        </div>
      </div>

      {/* 3. Slide-Over History & CSV Drawer (Unmounted during active blind test & inline result export to keep DOM blind + unique CSV button) */}
      {(!trial || drawerOpen) && !isBlindActive && (
        <CompareHistoryDrawer
          open={drawerOpen}
          onClose={() => setDrawerOpen(false)}
          logs={log}
          onImportCsv={(f) => void importCsv(f)}
        />
      )}
    </div>
  );
}
