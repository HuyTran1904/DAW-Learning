import { useEffect, useRef, useState } from "react";
import type { Score } from "./score";

// Deterministic mono buffer, shared by playback and signal tests.
export type Playback = Omit<Score, "beats"> & { beats: number };
export function render(score: Playback, rate: number) {
  const seconds = 60 / score.bpm;
  const pcm = new Float32Array(Math.round(rate * seconds * score.beats));
  let seed = 41;
  for (const n of score.notes) {
    const start = Math.round((n.tick / score.ppq) * seconds * rate);
    if (n.track === "Piano" || n.track === "Bass") {
      const size = Math.min(
        pcm.length - start,
        Math.round((n.length / score.ppq) * seconds * rate),
      );
      const f = 440 * 2 ** ((n.pitch - 69) / 12);
      for (let i = 0; i < size; i++) {
        const phase = (2 * Math.PI * i * f) / rate;
        const envelope = Math.min(
          1,
          i / (rate * 0.005),
          (size - i) / (rate * 0.015),
        );
        const wave = Math.sin(phase) + 0.22 * Math.sin(phase * 2);
        pcm[start + i] +=
          ((envelope * wave * n.velocity) / 440) *
          (n.track === "Piano" ? Math.exp((-2 * i) / rate) : 1);
      }
      continue;
    }
    for (let i = 0; i < rate * 0.23 && start + i < pcm.length; i++) {
      const t = i / rate;
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      const clap =
        (seed / 2147483648 - 1) *
        (0.6 + 0.4 * Math.sin(370 * t)) *
        Math.exp(-19 * t);
      const kick =
        Math.sin(2 * Math.PI * (53 * t + 2 * (1 - Math.exp(-55 * t)))) *
        Math.exp(-15 * t);
      pcm[start + i] +=
        ((n.track === "HiHat"
          ? clap * Math.exp(-65 * t)
          : n.track === "Clap"
            ? clap
            : kick) *
          n.velocity) /
        180;
    }
  }
  return pcm;
}
export function usePlayer() {
  const [level, setLevel] = useState(0);
  const audio = useRef<AudioContext | null>(null),
    source = useRef<AudioBufferSourceNode | null>(null),
    frame = useRef(0),
    start = useRef(0);
  const [playing, setPlaying] = useState(""),
    [position, setPosition] = useState(0);
  function stop() {
    const wasPlaying = !!source.current;
    cancelAnimationFrame(frame.current);
    source.current?.stop();
    source.current?.disconnect();
    source.current = null;
    setLevel(0);
    setPlaying("");
    setPosition(0);
    if (wasPlaying)
      window.dispatchEvent(
        new CustomEvent("daw-audio-state", { detail: { active: false } }),
      );
  }
  useEffect(() => {
    function exclusive(event: Event) {
      if ((event as CustomEvent).detail !== audio) stop();
    }
    window.addEventListener("daw-play", exclusive);
    window.addEventListener("blur", stop);
    return () => {
      window.removeEventListener("daw-play", exclusive);
      window.removeEventListener("blur", stop);
      stop();
      void audio.current?.close();
      audio.current = null;
    };
  }, []);
  function play(
    score: Playback,
    name: string,
    loop = true,
    region?: [number, number],
    click = false,
  ) {
    if (playing === name) {
      stop();
      return;
    }
    window.dispatchEvent(new CustomEvent("daw-play", { detail: audio }));
    const ctx = (audio.current ??= new AudioContext());
    void ctx.resume();
    const pcm = render(score, ctx.sampleRate),
      buffer = ctx.createBuffer(1, pcm.length, ctx.sampleRate);
    buffer.copyToChannel(pcm, 0);
    if (click) {
      for (let beat = 0; beat < score.beats; beat++) {
        const start = Math.round(((beat * 60) / score.bpm) * ctx.sampleRate);
        for (let i = 0; i < ctx.sampleRate * 0.03; i++)
          buffer.getChannelData(0)[start + i] +=
            0.22 *
            Math.sin((i * 2 * Math.PI * (beat ? 900 : 1350)) / ctx.sampleRate) *
            Math.exp((-i * 160) / ctx.sampleRate);
      }
    }
    const offset =
      source.current && loop
        ? (ctx.currentTime - start.current) % buffer.duration
        : 0;
    stop();
    const node = ctx.createBufferSource();
    node.buffer = buffer;
    node.loop = loop;
    const from = (region?.[0] ?? 0) * buffer.duration,
      to = (region?.[1] ?? 1) * buffer.duration;
    node.loopStart = from;
    node.loopEnd = to;
    node.onended = () => {
      if (source.current === node) stop();
    };
    const analyser = ctx.createAnalyser();
    analyser.fftSize = 1024;
    const samples = new Float32Array(analyser.fftSize);
    node.connect(analyser);
    analyser.connect(ctx.destination);
    node.addEventListener("ended", () => analyser.disconnect(), { once: true });
    source.current = node;
    const at = offset >= from && offset < to ? offset : from;
    start.current = ctx.currentTime - at;
    node.start(0, at);
    setPlaying(name);
    window.dispatchEvent(
      new CustomEvent("daw-audio-state", {
        detail: { active: true, label: name },
      }),
    );
    function update() {
      analyser.getFloatTimeDomainData(samples);
      let peak = 0;
      for (const sample of samples) peak = Math.max(peak, Math.abs(sample));
      setLevel(peak);
      setPosition(
        (from + ((ctx.currentTime - start.current - from) % (to - from))) /
          buffer.duration,
      );
      frame.current = requestAnimationFrame(update);
    }
    update();
  }
  return { playing, play, stop, position, level };
}
