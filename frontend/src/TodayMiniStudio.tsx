import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Play, Square, Volume2, VolumeX } from "lucide-react";
import { claimPlayback, observePlayback } from "./playbackFocus";

type StemKey = "kick" | "clap" | "bass" | "rhodes";

const STEMS: readonly { key: StemKey; label: string; domain: string }[] = [
  { key: "kick", label: "Kick", domain: "amber" },
  { key: "clap", label: "Clap", domain: "amber" },
  { key: "bass", label: "Bass", domain: "cyan" },
  { key: "rhodes", label: "Rhodes", domain: "violet" },
];

const BPM = 108;
const STEP_SEC = 60 / BPM / 4; // 16th note at 108 BPM

export function TodayMiniStudio({
  sessionMinutes,
  dueCount,
  dueUnit,
  dueLabel,
  resumeState,
  onClearChoice,
  checkedUnits,
  completedSkills,
  totalSkills,
  weekText,
}: {
  sessionMinutes: number | string;
  dueCount: number;
  dueUnit?: string;
  dueLabel?: string;
  resumeState?: unknown;
  onClearChoice?: () => void;
  checkedUnits: number;
  completedSkills: number;
  totalSkills: number;
  weekText: string;
}) {
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [activeStems, setActiveStems] = useState<Record<StemKey, boolean>>({
    kick: true,
    clap: true,
    bass: true,
    rhodes: true,
  });

  const stemsRef = useRef(activeStems);
  const mutedRef = useRef(muted);
  useEffect(() => {
    stemsRef.current = activeStems;
  }, [activeStems]);
  useEffect(() => {
    mutedRef.current = muted;
    if (masterRef.current && ctxRef.current) {
      masterRef.current.gain.setTargetAtTime(
        muted ? 0.0001 : 0.72,
        ctxRef.current.currentTime,
        0.02,
      );
    }
  }, [muted]);

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const timeRef = useRef<HTMLOutputElement>(null);
  const ctxRef = useRef<AudioContext | null>(null);
  const masterRef = useRef<GainNode | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const timerRef = useRef<number>(0);
  const rafRef = useRef<number>(0);
  const startAtRef = useRef<number>(0);
  const stepIdxRef = useRef<number>(0);
  const tokenRef = useRef<object>({});

  function stopGroove() {
    window.clearInterval(timerRef.current);
    timerRef.current = 0;
    setPlaying(false);
    window.dispatchEvent(
      new CustomEvent("daw-audio-state", { detail: { label: "" } }),
    );
  }

  function triggerStep(ctx: AudioContext, dest: AudioNode, step: number, when: number) {
    const s = stemsRef.current;

    // 1. Kick on steps 0, 7, 10 (Pop R&B pocket)
    if (s.kick && (step === 0 || step === 7 || step === 10)) {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(132, when);
      osc.frequency.exponentialRampToValueAtTime(44, when + 0.09);
      gain.gain.setValueAtTime(0.65, when);
      gain.gain.exponentialRampToValueAtTime(0.001, when + 0.22);
      osc.connect(gain).connect(dest);
      osc.start(when);
      osc.stop(when + 0.24);
    }

    // 2. Crisp R&B Clap/Rim on beats 2 & 4 (steps 4, 12)
    if (s.clap && (step === 4 || step === 12)) {
      const bufSize = Math.floor(ctx.sampleRate * 0.09);
      const buf = ctx.createBuffer(1, bufSize, ctx.sampleRate);
      const ch = buf.getChannelData(0);
      for (let i = 0; i < bufSize; i++) {
        ch[i] = (Math.random() * 2 - 1) * Math.exp(-i / (ctx.sampleRate * 0.022));
      }
      const noise = ctx.createBufferSource();
      noise.buffer = buf;
      const bp = ctx.createBiquadFilter();
      bp.type = "bandpass";
      bp.frequency.setValueAtTime(1850, when);
      bp.Q.setValueAtTime(1.3, when);
      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.45, when);
      gain.gain.exponentialRampToValueAtTime(0.001, when + 0.1);
      noise.connect(bp).connect(gain).connect(dest);
      noise.start(when);
    }

    // 3. Warm Sub/Synth Bass (A minor9 -> F maj7 pocket)
    if (s.bass && (step === 0 || step === 3 || step === 8 || step === 11)) {
      const notes = [55, 65.41, 43.65, 49.0];
      const hz = notes[step === 0 ? 0 : step === 3 ? 1 : step === 8 ? 2 : 3];
      const osc = ctx.createOscillator();
      const lp = ctx.createBiquadFilter();
      const gain = ctx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(hz, when);
      lp.type = "lowpass";
      lp.frequency.setValueAtTime(290, when);
      gain.gain.setValueAtTime(0.42, when);
      gain.gain.exponentialRampToValueAtTime(0.002, when + STEP_SEC * 2.4);
      osc.connect(lp).connect(gain).connect(dest);
      osc.start(when);
      osc.stop(when + STEP_SEC * 2.5);
    }

    // 4. Neo-Soul Rhodes Chord Stab on steps 0 & 8
    if (s.rhodes && (step === 0 || step === 8)) {
      const chord = step === 0 ? [220, 261.63, 329.63, 392] : [174.61, 220, 261.63, 329.63];
      for (const hz of chord) {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(hz, when);
        gain.gain.setValueAtTime(0.085, when);
        gain.gain.exponentialRampToValueAtTime(0.001, when + STEP_SEC * 6.5);
        osc.connect(gain).connect(dest);
        osc.start(when);
        osc.stop(when + STEP_SEC * 6.6);
      }
    }
  }

  async function togglePlay() {
    if (playing) {
      stopGroove();
      return;
    }
    const Ctor =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext })
        .webkitAudioContext;
    if (!Ctor) return;
    if (!ctxRef.current) {
      const ctx = new Ctor();
      const master = ctx.createGain();
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 128;
      analyser.smoothingTimeConstant = 0.78;
      master.gain.value = mutedRef.current ? 0.0001 : 0.72;
      master.connect(analyser);
      analyser.connect(ctx.destination);
      ctxRef.current = ctx;
      masterRef.current = master;
      analyserRef.current = analyser;
    }
    const ctx = ctxRef.current;
    if (ctx.state === "suspended") {
      try {
        await ctx.resume();
      } catch {
        return;
      }
    }
    claimPlayback(tokenRef.current);
    startAtRef.current = ctx.currentTime;
    stepIdxRef.current = 0;
    let nextNoteTime = ctx.currentTime + 0.02;

    const schedule = () => {
      if (!ctxRef.current || !masterRef.current) return;
      while (nextNoteTime < ctxRef.current.currentTime + 0.12) {
        triggerStep(
          ctxRef.current,
          masterRef.current,
          stepIdxRef.current % 16,
          nextNoteTime,
        );
        nextNoteTime += STEP_SEC;
        stepIdxRef.current += 1;
      }
    };
    schedule();
    window.clearInterval(timerRef.current);
    timerRef.current = window.setInterval(schedule, 40);
    setPlaying(true);
    window.dispatchEvent(
      new CustomEvent("daw-audio-state", {
        detail: { label: "Groove 108.0 BPM" },
      }),
    );
  }

  // 60fps Canvas Render Loop (Zero React State Re-renders!)
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const freqBuf = new Uint8Array(64);
    const waveBuf = new Uint8Array(64);

    const draw = (now: number) => {
      const c = canvas.getContext("2d");
      if (!c) return;
      const w = canvas.width;
      const h = canvas.height;
      c.clearRect(0, 0, w, h);

      // Subtle vertical bar divisions
      c.strokeStyle = "rgba(255, 255, 255, 0.045)";
      c.lineWidth = 1;
      for (let i = 1; i < 4; i++) {
        const gx = Math.round((w * i) / 4) + 0.5;
        c.beginPath();
        c.moveTo(gx, 0);
        c.lineTo(gx, h);
        c.stroke();
      }

      const analyser = analyserRef.current;
      if (playing && analyser && !mutedRef.current) {
        analyser.getByteFrequencyData(freqBuf);
        analyser.getByteTimeDomainData(waveBuf);
        if (ctxRef.current && timeRef.current) {
          const elapsed = Math.max(0, ctxRef.current.currentTime - startAtRef.current);
          const totalBeats = (elapsed * BPM) / 60;
          const bar = (Math.floor(totalBeats / 4) % 4) + 1;
          const beat = (Math.floor(totalBeats) % 4) + 1;
          const secStr = (elapsed % 60).toFixed(1).padStart(4, "0");
          timeRef.current.value = `00:${secStr} / Bar ${bar}.${beat}`;
        }
      } else if (!playing && timeRef.current) {
        timeRef.current.value = "00:00.0 / Bar 1.1";
      }

      // 1. Upper Smooth Cyan Waveform Trace
      c.beginPath();
      c.lineWidth = 1.65;
      c.strokeStyle = playing ? "#38bdf8" : "rgba(56, 189, 248, 0.42)";
      const midY = h * 0.36;
      const pts = 48;
      for (let i = 0; i <= pts; i++) {
        const x = (i / pts) * w;
        let y = midY;
        if (playing && !mutedRef.current) {
          const sample = (waveBuf[Math.min(63, Math.floor((i / pts) * 63))] - 128) / 128;
          y = midY + sample * 18;
        } else {
          y = midY + Math.sin(i * 0.36 + now * 0.0012) * 4.2;
        }
        if (i === 0) c.moveTo(x, y);
        else c.lineTo(x, y);
      }
      c.stroke();

      // 2. Lower 32-Bar Semantic Spectrum Equalizer (Amber -> Cyan -> Violet/Pink)
      const bars = 32;
      const gap = 3;
      const barW = (w - gap * (bars - 1) - 12) / bars;
      for (let i = 0; i < bars; i++) {
        let mag = 0.16 + 0.08 * Math.sin(i * 0.42);
        if (playing && !mutedRef.current) {
          const raw = freqBuf[Math.min(48, i + 1)] / 255;
          mag = Math.max(0.12, Math.min(1, raw * 0.92));
        }
        const bh = Math.max(3, mag * (h * 0.42));
        const bx = 6 + i * (barW + gap);
        const by = h - 5 - bh;
        c.fillStyle =
          i < 10
            ? "#f59e0b"
            : i < 21
              ? "#06b6d4"
              : i < 27
                ? "#a855f7"
                : "#ec4899";
        c.globalAlpha = playing ? 0.92 : 0.62;
        c.fillRect(bx, by, Math.max(2, barW), bh);
      }
      c.globalAlpha = 1;

      if (playing) {
        rafRef.current = requestAnimationFrame(draw);
      }
    };

    draw(performance.now());
    if (playing) {
      rafRef.current = requestAnimationFrame(draw);
    }
    return () => cancelAnimationFrame(rafRef.current);
  }, [playing, muted, activeStems]);

  // Keyboard shortcuts on /today: Space (toggle groove), M (mute)
  useEffect(() => {
    const release = observePlayback(tokenRef.current, stopGroove);
    const onKey = (e: KeyboardEvent) => {
      if (document.querySelector("dialog[open]")) return;
      const el = e.target as HTMLElement | null;
      if (
        el &&
        el.matches("input,textarea,select,button,a,[contenteditable]")
      )
        return;
      if (e.code === "Space" && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault();
        void togglePlay();
      } else if (
        e.key.toLowerCase() === "m" &&
        !e.ctrlKey &&
        !e.metaKey &&
        !e.altKey
      ) {
        e.preventDefault();
        setMuted((m) => !m);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => {
      release();
      window.removeEventListener("keydown", onKey);
      window.clearInterval(timerRef.current);
      void ctxRef.current?.close().catch(() => {});
      ctxRef.current = null;
    };
  }, [playing]);

  return (
    <div className="todayMiniStudio">
      <div className="miniStudioTopBar">
        <button
          type="button"
          className={"miniPlayTrigger" + (playing ? " isPlaying" : "")}
          aria-pressed={playing}
          onClick={() => void togglePlay()}
        >
          {playing ? <Square /> : <Play />}
          <span>
            {playing ? "Dừng nghe thử" : "Thử nghe tiếng đầu tiên"}
          </span>
        </button>

        <div className="miniStudioReadout">
          <button
            type="button"
            className={"miniMuteBtn" + (muted ? " isMuted" : "")}
            aria-label={muted ? "Bật tiếng" : "Tắt tiếng"}
            aria-pressed={muted}
            onClick={() => setMuted((m) => !m)}
            title="Phím M · Tắt/Bật tiếng"
          >
            {muted ? <VolumeX /> : <Volume2 />}
          </button>
          <output ref={timeRef} className="studioMono">
            00:00.0 / Bar 1.1
          </output>
        </div>
      </div>

      <div className="miniCanvasStage">
        <span className="miniCanvasHud studioMono">
          Buổi học {sessionMinutes} phút · {dueCount} lượt ôn
        </span>
        <canvas
          ref={canvasRef}
          width={520}
          height={86}
          aria-label="Phổ âm thanh thử nghiệm 108 BPM"
        />
      </div>

      <div className="miniStemRow" role="group" aria-label="Bật tắt lớp nhạc cụ">
        {STEMS.map((s) => {
          const on = activeStems[s.key];
          return (
            <button
              key={s.key}
              type="button"
              className={`miniStemBtn ${s.domain}` + (on ? " isOn" : " isOff")}
              aria-pressed={on}
              onClick={() =>
                setActiveStems((prev) => ({ ...prev, [s.key]: !prev[s.key] }))
              }
            >
              <i className="stemDot" aria-hidden="true" />
              <span>{s.label}</span>
            </button>
          );
        })}
      </div>

      <div className="miniStudioTelemetry">
        <Link to="/progress/calendar" className="miniTeleLink studioMono">
          {dueCount} lượt ôn tự học đến hạn
        </Link>
        {dueUnit && (
          <Link
            state={resumeState as Record<string, unknown> | undefined}
            onClick={onClearChoice}
            to={"/learn/self/" + dueUnit}
            className="miniTeleDueLink"
          >
            Chuyển sang ôn · {dueUnit} · {dueLabel}
          </Link>
        )}
        <span className="miniTeleStat studioMono">
          {checkedUnits}/350 bài · {completedSkills}/{totalSkills} kỹ năng
        </span>
        <span className="miniTeleStat studioMono">{weekText}</span>
      </div>
    </div>
  );
}
