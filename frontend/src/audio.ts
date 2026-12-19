import { useEffect, useRef, useState } from "react";
import type { Score } from "./score";

// Deterministic mono buffer, shared by playback and signal tests.
export function render(score: Score, rate: number) {
  const seconds = 60 / score.bpm;
  const pcm = new Float32Array(Math.round(rate * seconds * score.beats));
  let seed = 41;
  for (const n of score.notes) {
    const start = Math.round((n.tick / score.ppq) * seconds * rate);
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
      pcm[start + i] += ((n.track === "Clap" ? clap : kick) * n.velocity) / 180;
    }
  }
  return pcm;
}
export function usePlayer() {
  const audio = useRef<AudioContext | null>(null),
    source = useRef<AudioBufferSourceNode | null>(null),
    frame = useRef(0),
    start = useRef(0);
  const [playing, setPlaying] = useState(""),
    [position, setPosition] = useState(0);
  function stop() {
    cancelAnimationFrame(frame.current);
    source.current?.stop();
    source.current?.disconnect();
    source.current = null;
    setPlaying("");
    setPosition(0);
  }
  useEffect(() => {
    window.addEventListener("blur", stop);
    return () => {
      window.removeEventListener("blur", stop);
      stop();
      void audio.current?.close();
      audio.current = null;
    };
  }, []);
  function play(score: Score, name: string) {
    if (playing === name) {
      stop();
      return;
    }
    const ctx = (audio.current ??= new AudioContext());
    void ctx.resume();
    const pcm = render(score, ctx.sampleRate),
      buffer = ctx.createBuffer(1, pcm.length, ctx.sampleRate);
    buffer.copyToChannel(pcm, 0);
    const offset = source.current
      ? (ctx.currentTime - start.current) % buffer.duration
      : 0;
    stop();
    const node = ctx.createBufferSource();
    node.buffer = buffer;
    node.loop = true;
    node.connect(ctx.destination);
    source.current = node;
    start.current = ctx.currentTime - offset;
    node.start(0, offset);
    setPlaying(name);
    function update() {
      setPosition(((ctx.currentTime - start.current) / buffer.duration) % 1);
      frame.current = requestAnimationFrame(update);
    }
    update();
  }
  return { playing, play, stop, position };
}
