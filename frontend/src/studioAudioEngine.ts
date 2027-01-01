import { useEffect, useRef, useState } from "react";
import { drum } from "./drums10";
import { inspectPcm } from "./pcm10";
import { claimPlayback } from "./playbackFocus";
import type { Project } from "./models";
import { lanes } from "./song";
import {
  RHODES_BAR_CHORDS,
  type OutboardFxState,
  type ProQBand,
  type StudioMeterSnapshot,
  type StudioTrackId,
  type TrackChannelState,
} from "./studioTypes";

export interface LiveStudioEngineInput {
  project: Project;
  target: Project;
  loopOn: boolean;
  metronomeOn: boolean;
  referenceOn: boolean;
  mutedClipKeys: Set<string>;
  rhodesVolume: number;
  rhodesMuted: boolean;
  rhodesSolo: boolean;
  rhodesMutedBars: Set<number>;
  masterGainDb: number;
  trackStates: Record<StudioTrackId, TrackChannelState>;
  eqBands: ProQBand[];
  outboard: OutboardFxState;
}

interface TrackStripNodes {
  input: GainNode;
  drive: WaveShaperNode;
  filter: BiquadFilterNode;
  tone: BiquadFilterNode;
  eqHi: BiquadFilterNode;
  eqMid: BiquadFilterNode;
  pan: StereoPannerNode;
  fader: GainNode;
  revSend: GainNode;
  analyser: AnalyserNode;
  timeBuf: Float32Array<ArrayBuffer>;
}

const TRACK_ORDER: readonly StudioTrackId[] = [
  "Kick",
  "Clap",
  "HiHat",
  "Bass",
  "Rhodes",
];

function makeSaturationCurve(amount: number): Float32Array<ArrayBuffer> {
  const k = Math.max(0, amount) * 0.75;
  const n = 256;
  const curve = new Float32Array(new ArrayBuffer(n * 4));
  for (let i = 0; i < n; i++) {
    const x = (i * 2) / n - 1;
    curve[i] =
      k < 0.05
        ? x
        : ((3 + k) * x * 20 * (Math.PI / 180)) / (Math.PI + k * Math.abs(x));
  }
  return curve;
}

function createImpulseResponse(
  ctx: AudioContext,
  decaySec: number,
): AudioBuffer {
  const sr = ctx.sampleRate;
  const dur = Math.max(0.35, Math.min(4.2, decaySec));
  const length = Math.round(sr * dur);
  const impulse = ctx.createBuffer(2, length, sr);
  for (let ch = 0; ch < 2; ch++) {
    const data = impulse.getChannelData(ch);
    let seed = 1337 + ch * 7919;
    for (let i = 0; i < length; i++) {
      seed = (seed * 16807) % 2147483647;
      const noise = (seed / 2147483647) * 2 - 1;
      const env = Math.pow(1 - i / length, 2.4);
      data[i] = noise * env * 0.45;
    }
  }
  return impulse;
}

/** Logarithmic fader mapping: 0 -> 0, 100 -> 1.0 (0.0 dB Unity Gain matching backend) */
export function faderVolumeToGain(vol: number): number {
  if (vol <= 0) return 0;
  const db = 20 * Math.log10(vol / 100);
  return Math.min(1.25, Math.max(0, Math.pow(10, db / 20)));
}

function midiToHz(midi: number): number {
  return 440 * Math.pow(2, (midi - 69) / 12);
}

export function useStudioLookaheadEngine(
  input: LiveStudioEngineInput,
  meterRef: React.MutableRefObject<StudioMeterSnapshot>,
) {
  const [playing, setPlaying] = useState(false);
  const [deviceError, setDeviceError] = useState("");
  const [position, setPosition] = useState(0);

  const inputRef = useRef(input);
  inputRef.current = input;

  const ctxRef = useRef<AudioContext | null>(null);
  const stripsRef = useRef<Record<StudioTrackId, TrackStripNodes> | null>(null);
  const proqFiltersRef = useRef<BiquadFilterNode[]>([]);
  const tapeNodeRef = useRef<WaveShaperNode | null>(null);
  const compNodeRef = useRef<DynamicsCompressorNode | null>(null);
  const reverbConvolverRef = useRef<ConvolverNode | null>(null);
  const reverbWetRef = useRef<GainNode | null>(null);
  const masterGainRef = useRef<GainNode | null>(null);
  const fftAnalyserRef = useRef<AnalyserNode | null>(null);
  const analyserLRef = useRef<AnalyserNode | null>(null);
  const analyserRRef = useRef<AnalyserNode | null>(null);
  const lastDecayRef = useRef(input.outboard.reverbDecay);

  const drumBuffersRef = useRef<Map<string, AudioBuffer>>(new Map());
  const activeVoicesRef = useRef<Set<AudioScheduledSourceNode>>(new Set());

  const isPlayingRef = useRef(false);
  const stepIndexRef = useRef(0);
  const nextStepTimeRef = useRef(0);
  const stepDurationRef = useRef(0.15);
  const lastStepTimestampRef = useRef(0);
  const schedulerTimerRef = useRef<number | null>(null);
  const rafRef = useRef(0);

  function getOrBuildGraph(): AudioContext | null {
    const AudioCtx =
      window.AudioContext ||
      (window as unknown as { webkitAudioContext?: typeof AudioContext })
        .webkitAudioContext;
    if (!AudioCtx) return null;

    if (ctxRef.current && stripsRef.current) {
      if (ctxRef.current.state === "suspended") {
        void ctxRef.current.resume().catch(() => {});
      }
      return ctxRef.current;
    }

    try {
      const ctx = new AudioCtx();
      ctxRef.current = ctx;

      const masterBusIn = ctx.createGain();
      masterBusIn.gain.value = 0.9;

      // Plate Reverb bus
      const convolver = ctx.createConvolver();
      convolver.buffer = createImpulseResponse(
        ctx,
        inputRef.current.outboard.reverbDecay,
      );
      lastDecayRef.current = inputRef.current.outboard.reverbDecay;
      const revWet = ctx.createGain();
      revWet.gain.value = (inputRef.current.outboard.reverbMix / 100) * 0.55;
      convolver.connect(revWet);
      revWet.connect(masterBusIn);
      reverbConvolverRef.current = convolver;
      reverbWetRef.current = revWet;

      // 5 individual Track Channel Strips
      const strips = {} as Record<StudioTrackId, TrackStripNodes>;
      for (const id of TRACK_ORDER) {
        const inputGain = ctx.createGain();
        const drive = ctx.createWaveShaper();
        drive.oversample = "2x";
        const filter = ctx.createBiquadFilter();
        filter.type = "lowpass";
        const tone = ctx.createBiquadFilter();
        tone.type = "peaking";
        tone.frequency.value = 1200;
        tone.Q.value = 0.8;
        const eqHi = ctx.createBiquadFilter();
        eqHi.type = "highshelf";
        eqHi.frequency.value = 6500;
        const eqMid = ctx.createBiquadFilter();
        eqMid.type = "peaking";
        eqMid.frequency.value = 1100;
        eqMid.Q.value = 1.1;
        const pan = ctx.createStereoPanner();
        const fader = ctx.createGain();
        const revSend = ctx.createGain();
        const analyser = ctx.createAnalyser();
        analyser.fftSize = 128;

        inputGain.connect(drive);
        drive.connect(filter);
        filter.connect(tone);
        tone.connect(eqHi);
        eqHi.connect(eqMid);
        eqMid.connect(pan);
        pan.connect(fader);
        fader.connect(analyser);
        fader.connect(masterBusIn);
        fader.connect(revSend);
        revSend.connect(convolver);

        strips[id] = {
          input: inputGain,
          drive,
          filter,
          tone,
          eqHi,
          eqMid,
          pan,
          fader,
          revSend,
          analyser,
          timeBuf: new Float32Array(new ArrayBuffer(128 * 4)),
        };
      }
      stripsRef.current = strips;

      // Master Bus: 4 Pro-Q BiquadFilterNodes -> Tape Saturator -> SSL G-Bus Comp -> Master Gain
      const proqFilters = inputRef.current.eqBands.map((b) => {
        const f = ctx.createBiquadFilter();
        f.type = b.type;
        f.frequency.value = b.freq;
        f.gain.value = b.gain;
        f.Q.value = b.q;
        return f;
      });
      proqFiltersRef.current = proqFilters;

      const tape = ctx.createWaveShaper();
      tape.oversample = "2x";
      tape.curve = makeSaturationCurve(inputRef.current.outboard.tapeDrive);
      tapeNodeRef.current = tape;

      const comp = ctx.createDynamicsCompressor();
      comp.threshold.value = inputRef.current.outboard.compThresh;
      comp.ratio.value = inputRef.current.outboard.compRatio;
      comp.knee.value = 6;
      comp.attack.value = 0.008;
      comp.release.value = 0.14;
      compNodeRef.current = comp;

      const masterGain = ctx.createGain();
      masterGainRef.current = masterGain;

      const fftAnalyser = ctx.createAnalyser();
      fftAnalyser.fftSize = 256;
      fftAnalyser.smoothingTimeConstant = 0.78;
      fftAnalyserRef.current = fftAnalyser;

      const splitter = ctx.createChannelSplitter(2);
      const analyserL = ctx.createAnalyser();
      const analyserR = ctx.createAnalyser();
      analyserL.fftSize = 256;
      analyserR.fftSize = 256;
      analyserLRef.current = analyserL;
      analyserRRef.current = analyserR;

      let head: AudioNode = masterBusIn;
      for (const f of proqFilters) {
        head.connect(f);
        head = f;
      }
      head.connect(tape);
      tape.connect(comp);
      comp.connect(masterGain);
      masterGain.connect(fftAnalyser);
      masterGain.connect(splitter);
      splitter.connect(analyserL, 0);
      splitter.connect(analyserR, 1);
      masterGain.connect(ctx.destination);

      syncAllDspParams(ctx);
      return ctx;
    } catch {
      setDeviceError(
        "Không khởi tạo được Web Audio DSP. Kiểm tra thiết bị âm thanh.",
      );
      return null;
    }
  }

  function syncAllDspParams(ctx: AudioContext) {
    const now = ctx.currentTime;
    const st = inputRef.current;
    const activeProj = st.referenceOn ? st.target : st.project;
    const strips = stripsRef.current;
    if (strips) {
      const anySolo =
        activeProj.mixer.some((m) => m.solo) || (!st.referenceOn && st.rhodesSolo);
      TRACK_ORDER.forEach((id, idx) => {
        const node = strips[id];
        const fx = st.trackStates[id];
        const isRhodes = id === "Rhodes";
        const mute = isRhodes
          ? st.referenceOn || st.rhodesMuted
          : Boolean(activeProj.mixer[idx]?.mute);
        const solo = isRhodes
          ? !st.referenceOn && st.rhodesSolo
          : Boolean(activeProj.mixer[idx]?.solo);
        const vol = isRhodes
          ? st.rhodesVolume
          : (activeProj.mixer[idx]?.volume ?? 80);

        const audible = !mute && (!anySolo || solo);
        const targetGain = audible ? faderVolumeToGain(vol) : 0;

        node.drive.curve = makeSaturationCurve(fx.drive);
        const cutoff = 320 * Math.pow(60, fx.filter / 100);
        node.filter.frequency.setTargetAtTime(
          Math.min(20000, cutoff),
          now,
          0.015,
        );
        const toneDb = ((fx.tone - 50) / 50) * 6;
        node.tone.gain.setTargetAtTime(toneDb, now, 0.015);

        node.eqHi.gain.setTargetAtTime(fx.eqOn ? fx.hi : 0, now, 0.015);
        node.eqMid.gain.setTargetAtTime(fx.eqOn ? fx.mid : 0, now, 0.015);
        node.pan.pan.setTargetAtTime(
          Math.max(-1, Math.min(1, fx.pan / 50)),
          now,
          0.015,
        );
        node.fader.gain.setTargetAtTime(targetGain, now, 0.015);
        node.revSend.gain.setTargetAtTime((fx.reverb / 100) * 0.45, now, 0.015);
      });
    }

    // Pro-Q 4 bands
    proqFiltersRef.current.forEach((f, idx) => {
      const b = st.eqBands[idx];
      if (!b) return;
      f.type = b.type;
      f.frequency.setTargetAtTime(b.freq, now, 0.015);
      f.gain.setTargetAtTime(b.gain, now, 0.015);
      f.Q.setTargetAtTime(b.q, now, 0.015);
    });

    // Outboard FX
    if (tapeNodeRef.current) {
      tapeNodeRef.current.curve = makeSaturationCurve(st.outboard.tapeDrive);
    }
    if (compNodeRef.current) {
      compNodeRef.current.threshold.setTargetAtTime(
        st.outboard.compThresh,
        now,
        0.015,
      );
      compNodeRef.current.ratio.setTargetAtTime(
        st.outboard.compRatio,
        now,
        0.015,
      );
    }
    if (reverbWetRef.current) {
      reverbWetRef.current.gain.setTargetAtTime(
        (st.outboard.reverbMix / 100) * 0.55,
        now,
        0.015,
      );
    }
    if (
      reverbConvolverRef.current &&
      Math.abs(lastDecayRef.current - st.outboard.reverbDecay) > 0.15
    ) {
      lastDecayRef.current = st.outboard.reverbDecay;
      reverbConvolverRef.current.buffer = createImpulseResponse(
        ctx,
        st.outboard.reverbDecay,
      );
    }
    if (masterGainRef.current) {
      const makeupLin = Math.pow(
        10,
        (st.outboard.compMakeup + st.masterGainDb) / 20,
      );
      masterGainRef.current.gain.setTargetAtTime(
        Math.min(2.4, Math.max(0.001, makeupLin)),
        now,
        0.015,
      );
    }
  }

  // Continuously sync DSP params smoothly (zero zipper noise via setTargetAtTime)
  useEffect(() => {
    if (ctxRef.current) syncAllDspParams(ctxRef.current);
  }, [
    input.project.mixer,
    input.target.mixer,
    input.referenceOn,
    input.rhodesVolume,
    input.rhodesMuted,
    input.rhodesSolo,
    input.masterGainDb,
    input.trackStates,
    input.eqBands,
    input.outboard,
  ]);

  function getDrumBuffer(ctx: AudioContext, kind: "Kick" | "Clap" | "HiHat") {
    const key = `${ctx.sampleRate}:${kind}`;
    let buf = drumBuffersRef.current.get(key);
    if (!buf) {
      const drumIdx = kind === "Kick" ? 0 : kind === "Clap" ? 2 : 3;
      const pcm = drum(drumIdx, ctx.sampleRate, undefined, 0.92);
      buf = ctx.createBuffer(1, pcm.length, ctx.sampleRate);
      buf.copyToChannel(pcm as Float32Array<ArrayBuffer>, 0);
      drumBuffersRef.current.set(key, buf);
    }
    return buf;
  }

  function registerVoice(node: AudioScheduledSourceNode) {
    activeVoicesRef.current.add(node);
    node.onended = () => {
      activeVoicesRef.current.delete(node);
    };
  }

  function triggerDrum(
    ctx: AudioContext,
    kind: "Kick" | "Clap" | "HiHat",
    time: number,
    velocity: number,
  ) {
    const strip = stripsRef.current?.[kind];
    if (!strip) return;
    const src = ctx.createBufferSource();
    src.buffer = getDrumBuffer(ctx, kind);
    const g = ctx.createGain();
    g.gain.value = Math.max(0.04, Math.min(1.1, velocity / 100));
    src.connect(g);
    g.connect(strip.input);
    registerVoice(src);
    src.start(time);
  }

  function triggerBass808(
    ctx: AudioContext,
    midiPitch: number,
    time: number,
    durSec: number,
    velocity: number,
  ) {
    const strip = stripsRef.current?.Bass;
    if (!strip) return;
    const osc = ctx.createOscillator();
    const sub = ctx.createOscillator();
    const env = ctx.createGain();
    const freq = midiToHz(midiPitch);
    const velGain = Math.max(0.08, Math.min(0.75, (velocity / 127) * 0.65));

    osc.type = "triangle";
    sub.type = "sine";
    osc.frequency.setValueAtTime(freq * 1.45, time);
    osc.frequency.exponentialRampToValueAtTime(freq, time + 0.032);
    sub.frequency.setValueAtTime(freq, time);

    const safeDur = Math.max(0.09, Math.min(2.4, durSec));
    env.gain.setValueAtTime(0.0001, time);
    env.gain.linearRampToValueAtTime(velGain, time + 0.008);
    env.gain.exponentialRampToValueAtTime(
      Math.max(0.0001, velGain * 0.65),
      time + safeDur * 0.72,
    );
    env.gain.exponentialRampToValueAtTime(0.0001, time + safeDur + 0.04);

    osc.connect(env);
    sub.connect(env);
    env.connect(strip.input);
    registerVoice(osc);
    registerVoice(sub);
    osc.start(time);
    sub.start(time);
    osc.stop(time + safeDur + 0.06);
    sub.stop(time + safeDur + 0.06);
  }

  function triggerRhodesChord(
    ctx: AudioContext,
    notes: readonly number[],
    time: number,
    durSec: number,
  ) {
    const strip = stripsRef.current?.Rhodes;
    if (!strip) return;
    for (const midi of notes) {
      const osc = ctx.createOscillator();
      const tine = ctx.createOscillator();
      const env = ctx.createGain();
      const f = midiToHz(midi);
      osc.type = "sine";
      tine.type = "triangle";
      osc.frequency.setValueAtTime(f, time);
      tine.frequency.setValueAtTime(f * 2, time);

      const tineGain = ctx.createGain();
      tineGain.gain.setValueAtTime(0.08, time);
      tineGain.gain.exponentialRampToValueAtTime(0.001, time + 0.25);

      env.gain.setValueAtTime(0.0001, time);
      env.gain.linearRampToValueAtTime(0.11, time + 0.015);
      env.gain.exponentialRampToValueAtTime(0.0001, time + durSec);

      osc.connect(env);
      tine.connect(tineGain);
      tineGain.connect(env);
      env.connect(strip.input);
      registerVoice(osc);
      registerVoice(tine);
      osc.start(time);
      tine.start(time);
      osc.stop(time + durSec + 0.05);
      tine.stop(time + durSec + 0.05);
    }
  }

  function triggerMetronome(ctx: AudioContext, time: number, isDownbeat: boolean) {
    if (!masterGainRef.current) return;
    const osc = ctx.createOscillator();
    const env = ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(isDownbeat ? 1420 : 940, time);
    env.gain.setValueAtTime(0.0001, time);
    env.gain.linearRampToValueAtTime(isDownbeat ? 0.24 : 0.14, time + 0.002);
    env.gain.exponentialRampToValueAtTime(0.0001, time + 0.032);
    osc.connect(env);
    env.connect(ctx.destination);
    registerVoice(osc);
    osc.start(time);
    osc.stop(time + 0.04);
  }

  function scheduleStep(ctx: AudioContext, stepIdx: number, time: number) {
    const st = inputRef.current;
    const activeProj = st.referenceOn ? st.target : st.project;
    const mode = activeProj.mode;
    const bpm = activeProj.patterns[activeProj.active]?.score.bpm || 100;
    const stepDur = 60 / bpm / 4;

    const bar = Math.floor(stepIdx / 16) % 4;
    const stepInBar = stepIdx % 16;
    const tickStart = stepInBar * 600;
    const tickEnd = tickStart + 600;

    if (st.metronomeOn && stepInBar % 4 === 0) {
      triggerMetronome(ctx, time, stepInBar === 0);
    }

    if (mode === "PAT") {
      const pat = activeProj.patterns[activeProj.active];
      if (pat) {
        for (const n of pat.score.notes) {
          if (n.tick >= tickStart && n.tick < tickEnd) {
            const subOffset = ((n.tick - tickStart) / 600) * stepDur;
            if (n.track === "Kick" || n.track === "Clap" || n.track === "HiHat") {
              triggerDrum(ctx, n.track, time + subOffset, n.velocity);
            } else if (n.track === "Bass") {
              const dur = (n.length / pat.score.ppq) * (60 / bpm);
              triggerBass808(ctx, n.pitch, time + subOffset, dur, n.velocity);
            }
          }
        }
      }
      if (!st.referenceOn && stepInBar === 0 && !st.rhodesMuted && !st.rhodesMutedBars.has(0)) {
        triggerRhodesChord(ctx, RHODES_BAR_CHORDS[0].notes, time, stepDur * 15);
      }
    } else {
      // SONG mode: respect placed clips & mutedClipKeys on FL Playlist
      activeProj.clips.forEach((clip, clipIdx) => {
        if (clip.bar !== bar) return;
        const clipKey = `${clipIdx}-${clip.pattern}-${clip.bar}`;
        if (!st.referenceOn && st.mutedClipKeys.has(clipKey)) return;
        const pat = activeProj.patterns[clip.pattern];
        if (!pat) return;
        for (const n of pat.score.notes) {
          if (n.tick >= clip.length) continue;
          if (!st.referenceOn && st.mutedClipKeys.has(`${n.track}:${bar}`))
            continue;
          if (n.tick >= tickStart && n.tick < tickEnd) {
            const subOffset = ((n.tick - tickStart) / 600) * stepDur;
            if (n.track === "Kick" || n.track === "Clap" || n.track === "HiHat") {
              triggerDrum(ctx, n.track, time + subOffset, n.velocity);
            } else if (n.track === "Bass") {
              const lenTicks = Math.min(n.length, clip.length - n.tick);
              const dur = (lenTicks / pat.score.ppq) * (60 / bpm);
              triggerBass808(ctx, n.pitch, time + subOffset, dur, n.velocity);
            }
          }
        }
      });

      if (
        !st.referenceOn &&
        stepInBar === 0 &&
        !st.rhodesMuted &&
        !st.rhodesMutedBars.has(bar)
      ) {
        triggerRhodesChord(
          ctx,
          RHODES_BAR_CHORDS[bar].notes,
          time,
          stepDur * 15,
        );
      }
    }
  }

  function resetMeterIdle() {
    const m = meterRef.current;
    m.playing = false;
    m.label = "";
    m.peakL = 0;
    m.peakR = 0;
    m.rmsDb = null;
    m.truePeakDb = null;
    m.lufsApprox = null;
    m.phaseCorr = null;
    m.gainReductionDb = 0;
    m.laneLevels = [0, 0, 0, 0, 0];
    m.freqBins.fill(0);
    m.waveL.fill(0);
    m.waveR.fill(0);
  }

  function stopVoices() {
    for (const v of activeVoicesRef.current) {
      try {
        v.stop();
      } catch {
        // already ended
      }
    }
    activeVoicesRef.current.clear();
  }

  function stop(resetToZero = true) {
    const wasPlaying = isPlayingRef.current;
    isPlayingRef.current = false;
    if (schedulerTimerRef.current !== null) {
      window.clearInterval(schedulerTimerRef.current);
      schedulerTimerRef.current = null;
    }
    cancelAnimationFrame(rafRef.current);
    stopVoices();
    setPlaying(false);
    if (resetToZero) {
      stepIndexRef.current = 0;
      meterRef.current.position = 0;
      setPosition(0);
    }
    resetMeterIdle();
    if (wasPlaying) {
      window.dispatchEvent(
        new CustomEvent("daw-audio-state", { detail: { active: false } }),
      );
    }
  }

  function startPlayback() {
    const ctx = getOrBuildGraph();
    if (!ctx) return;
    claimPlayback(ctxRef);
    setDeviceError("");

    const st = inputRef.current;
    const activeProj = st.referenceOn ? st.target : st.project;
    const totalSteps = activeProj.mode === "SONG" ? 64 : 16;
    if (stepIndexRef.current >= totalSteps) stepIndexRef.current = 0;

    isPlayingRef.current = true;
    nextStepTimeRef.current = ctx.currentTime + 0.03;
    lastStepTimestampRef.current = nextStepTimeRef.current;
    setPlaying(true);

    window.dispatchEvent(
      new CustomEvent("daw-audio-state", {
        detail: { active: true, label: st.referenceOn ? "Mẫu A/B" : "Studio DAW" },
      }),
    );

    // Zero-Drift Lookahead Scheduler (25ms interval, 120ms audioCtx.currentTime lookahead)
    if (schedulerTimerRef.current !== null) {
      window.clearInterval(schedulerTimerRef.current);
    }
    schedulerTimerRef.current = window.setInterval(() => {
      if (!isPlayingRef.current || !ctxRef.current) return;
      const c = ctxRef.current;
      const lookahead = 0.12;
      while (nextStepTimeRef.current < c.currentTime + lookahead) {
        const curInput = inputRef.current;
        const proj = curInput.referenceOn ? curInput.target : curInput.project;
        const bpm = proj.patterns[proj.active]?.score.bpm || 100;
        const stepDur = 60 / bpm / 4;
        stepDurationRef.current = stepDur;
        const stepsCount = proj.mode === "SONG" ? 64 : 16;

        scheduleStep(c, stepIndexRef.current, nextStepTimeRef.current);
        lastStepTimestampRef.current = nextStepTimeRef.current;

        const nextIdx = stepIndexRef.current + 1;
        if (nextIdx >= stepsCount) {
          if (curInput.loopOn) {
            stepIndexRef.current = 0;
          } else {
            // Stop cleanly after last step finishes
            const remainMs = Math.max(
              30,
              (nextStepTimeRef.current + stepDur - c.currentTime) * 1000,
            );
            window.setTimeout(() => {
              if (isPlayingRef.current) stop(true);
            }, remainMs);
            isPlayingRef.current = false;
            if (schedulerTimerRef.current !== null) {
              window.clearInterval(schedulerTimerRef.current);
              schedulerTimerRef.current = null;
            }
            break;
          }
        } else {
          stepIndexRef.current = nextIdx;
        }
        nextStepTimeRef.current += stepDur;
      }
    }, 25);

    // 60fps Stereo VU, Goniometer, FFT, Gain Reduction & Playhead Telemetry Loop
    const tmpL = new Float32Array(256);
    const tmpR = new Float32Array(256);
    const tmpFreq = new Uint8Array(
      fftAnalyserRef.current?.frequencyBinCount ?? 128,
    );
    let lastPosSync = 0;

    const tickMeters = (ts: number) => {
      if (!isPlayingRef.current || !ctxRef.current) return;
      const c = ctxRef.current;
      const curInput = inputRef.current;
      const proj = curInput.referenceOn ? curInput.target : curInput.project;
      const stepsCount = proj.mode === "SONG" ? 64 : 16;
      const stepDur = stepDurationRef.current || 0.15;

      // Interpolate smooth playhead between scheduled steps
      const timeIntoStep = Math.max(
        0,
        Math.min(1, (c.currentTime - (lastStepTimestampRef.current - stepDur)) / stepDur),
      );
      const displayStep =
        (stepIndexRef.current - 1 + stepsCount + timeIntoStep) % stepsCount;
      const norm = displayStep / stepsCount;

      analyserLRef.current?.getFloatTimeDomainData(tmpL);
      analyserRRef.current?.getFloatTimeDomainData(tmpR);
      fftAnalyserRef.current?.getByteFrequencyData(tmpFreq);

      const statsL = inspectPcm(tmpL);
      const statsR = inspectPcm(tmpR);
      let dot = 0;
      let powL = 0;
      let powR = 0;
      for (let i = 0; i < tmpL.length; i++) {
        dot += tmpL[i] * tmpR[i];
        powL += tmpL[i] * tmpL[i];
        powR += tmpR[i] * tmpR[i];
      }
      const denom = Math.sqrt(powL * powR);
      const phase = denom > 1e-6 ? Math.max(-1, Math.min(1, dot / denom)) : 0;
      const peakMax = Math.max(statsL.peak, statsR.peak);
      const rmsAvg = (statsL.rms + statsR.rms) * 0.5;

      const laneLevels: [number, number, number, number, number] = [0, 0, 0, 0, 0];
      const strips = stripsRef.current;
      if (strips) {
        TRACK_ORDER.forEach((id, idx) => {
          const s = strips[id];
          s.analyser.getFloatTimeDomainData(s.timeBuf);
          laneLevels[idx] = Math.min(1, inspectPcm(s.timeBuf).peak * 1.4);
        });
      }

      const m = meterRef.current;
      m.playing = true;
      m.label = curInput.referenceOn ? "Mẫu" : "mine";
      m.position = norm;
      m.peakL = statsL.peak;
      m.peakR = statsR.peak;
      m.rmsDb = rmsAvg > 1e-5 ? 20 * Math.log10(rmsAvg) : -60;
      m.truePeakDb = peakMax > 1e-5 ? 20 * Math.log10(peakMax) : -60;
      m.lufsApprox = rmsAvg > 1e-5 ? 20 * Math.log10(rmsAvg) - 0.691 : -60;
      m.phaseCorr = phase;
      m.gainReductionDb = Math.abs(compNodeRef.current?.reduction || 0);
      m.laneLevels = laneLevels;
      m.freqBins.set(tmpFreq);
      m.waveL.set(tmpL);
      m.waveR.set(tmpR);

      if (ts - lastPosSync > 45) {
        lastPosSync = ts;
        setPosition(norm);
      }
      rafRef.current = requestAnimationFrame(tickMeters);
    };

    cancelAnimationFrame(rafRef.current);
    rafRef.current = requestAnimationFrame(tickMeters);
  }

  function togglePlay() {
    if (isPlayingRef.current) {
      stop(false);
    } else {
      startPlayback();
    }
  }

  function rewind() {
    stepIndexRef.current = 0;
    meterRef.current.position = 0;
    setPosition(0);
    if (isPlayingRef.current && ctxRef.current) {
      stopVoices();
      nextStepTimeRef.current = ctxRef.current.currentTime + 0.025;
      lastStepTimestampRef.current = nextStepTimeRef.current;
    }
  }

  function seek(normalized: number) {
    const clamped = Math.max(0, Math.min(0.999, normalized));
    const mode = inputRef.current.project.mode;
    const totalSteps = mode === "SONG" ? 64 : 16;
    stepIndexRef.current = Math.floor(clamped * totalSteps) % totalSteps;
    meterRef.current.position = clamped;
    setPosition(clamped);
    if (isPlayingRef.current && ctxRef.current) {
      stopVoices();
      nextStepTimeRef.current = ctxRef.current.currentTime + 0.025;
      lastStepTimestampRef.current = nextStepTimeRef.current;
    }
  }

  function auditionLane(laneIdx: number) {
    const ctx = getOrBuildGraph();
    if (!ctx) return;
    const now = ctx.currentTime + 0.005;
    if (laneIdx === 0 || laneIdx === 1 || laneIdx === 2) {
      triggerDrum(ctx, lanes[laneIdx] as "Kick" | "Clap" | "HiHat", now, 98);
    } else if (laneIdx === 3) {
      triggerBass808(ctx, 33, now, 0.35, 102);
    } else if (laneIdx === 4) {
      triggerRhodesChord(ctx, RHODES_BAR_CHORDS[0].notes, now, 0.55);
    }
  }

  function auditionPitch(midiPitch: number, velocity = 98) {
    const ctx = getOrBuildGraph();
    if (!ctx) return;
    const now = ctx.currentTime + 0.005;
    if (midiPitch <= 48) {
      triggerBass808(ctx, midiPitch, now, 0.32, velocity);
    } else {
      triggerRhodesChord(ctx, [midiPitch], now, 0.42);
    }
  }

  // Exclusive playback focus & strict cleanup on unmount / window blur
  useEffect(() => {
    function onExclusive(e: Event) {
      if ((e as CustomEvent).detail !== ctxRef) stop(false);
    }
    window.addEventListener("daw-play", onExclusive);
    return () => {
      window.removeEventListener("daw-play", onExclusive);
      stop(true);
      if (ctxRef.current) {
        void ctxRef.current.close();
        ctxRef.current = null;
      }
      stripsRef.current = null;
      drumBuffersRef.current.clear();
    };
  }, []);

  return {
    playing,
    position,
    deviceError,
    togglePlay,
    startPlayback,
    stop,
    rewind,
    seek,
    auditionLane,
    auditionPitch,
  };
}
