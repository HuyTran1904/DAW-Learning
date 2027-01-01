import { voice, keyboards, basses } from "./voices10";
import { drum, kits } from "./drums10";
import { PcmCache, inspectPcm } from "./pcm10";
import { useEffect, useRef, useState } from "react";
import { headroom } from "./pcm10";
import { claimPlayback } from "./playbackFocus";
import type { Score } from "./score";

const voices = new PcmCache();
// Deterministic mono buffer, shared by playback and signal tests.
export type Playback = Omit<Score, "beats"> & {
  targetRms?: number;
  beats: number;
  fullTails?: boolean;
};
export function renderBuses(
  score: Playback,
  rate: number,
  colors?: { keys: string; bass: string; kit: string },
) {
  const stems = new Map<Score["notes"][number]["track"], Float32Array>();
  const seconds = 60 / score.bpm;
  const pcm = new Float32Array(Math.round(rate * seconds * score.beats));
  for (const n of score.notes) {
    const start = Math.round((n.tick / score.ppq) * seconds * rate);
    if (start < 0 || start >= pcm.length) continue;
    const size = Math.min(
      pcm.length - start,
      Math.round((n.length / score.ppq) * seconds * rate),
    );
    if (size < 1) continue;
    let bus = stems.get(n.track);
    if (!bus) {
      bus = new Float32Array(pcm.length);
      stems.set(n.track, bus);
    }
    const melodic = n.track === "Piano" || n.track === "Bass";
    const instrument =
      n.track === "Piano"
        ? keyboards[colors?.keys ?? "Grand Piano"]
        : basses[colors?.bass ?? "Finger Bass"];
    const key = [
      rate,
      n.track,
      n.pitch,
      n.velocity,
      melodic ? size : "",
      colors?.keys,
      colors?.bass,
      colors?.kit,
    ].join("/");
    const samples = voices.sample(key, () =>
      melodic
        ? voice(instrument, n.pitch, n.velocity, size, rate)
        : drum(
            n.track === "Kick" ? 0 : n.track === "Clap" ? 2 : 3,
            rate,
            colors ? kits[colors.kit] : undefined,
            n.velocity / 127,
          ),
    );
    // Keep the isolated clap drill's 230 ms window. A long kick tail
    // must not impersonate an onset in the empty comparison slot.
    const end = Math.min(
      samples.length,
      pcm.length - start,
      melodic || score.fullTails ? Infinity : Math.round(0.23 * rate),
    );
    for (let i = 0; i < end; i++) {
      const edge =
        end < samples.length ? Math.min(1, (end - i - 1) / (0.006 * rate)) : 1;
      bus[start + i] += samples[i] * edge;
    }
  }
  let peak = 0;
  for (const bus of stems.values()) {
    peak = Math.max(peak, inspectPcm(bus).peak);
    for (let i = 0; i < pcm.length; i++) pcm[i] += bus[i];
  }
  peak = Math.max(peak, inspectPcm(pcm).peak);
  // Leave headroom even for subsets whose cancellation disappears on solo.
  if (colors)
    for (let i = 0; i < pcm.length; i++) {
      let bound = 0;
      for (const bus of stems.values()) bound += Math.abs(bus[i]);
      peak = Math.max(peak, bound);
    }
  if (peak > 0.92)
    for (const bus of [...stems.values(), pcm]) {
      for (let i = 0; i < bus.length; i++) bus[i] *= 0.92 / peak;
    }
  return { pcm, stems };
}
export function render(score: Playback, rate: number) {
  return renderBuses(score, rate).pcm;
}
export function usePlayer(
  onFrame?: (name: string, position: number, peak: number) => void,
) {
  const [deviceError, complain] = useState("");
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
    complete?: () => void,
    recorded?: {channels:Float32Array[];rate:number},
  ) {
    if (playing === name) {
      stop();
      return;
    }
    claimPlayback(audio);
    complain("");
    let ctx: AudioContext;
    function blocked() {
      stop();
      complain("Không phát được âm thanh. Kiểm tra thiết bị và bấm phát lại.");
    }
    try {
      ctx = audio.current ??= new AudioContext();
      void ctx.resume().catch(() => {
        if (source.current === node) blocked();
      });
    } catch {
      blocked();
      return;
    }
    const pcm = recorded?.channels[0] ?? render(score, ctx.sampleRate),
      buffer = ctx.createBuffer(recorded?.channels.length ?? 1, pcm.length, recorded?.rate ?? ctx.sampleRate);
    if(score.targetRms){
      const {peak,rms}=inspectPcm(pcm)
      const factor=Math.min(1,score.targetRms/(rms||1),0.85/(peak||1))
      for(let i=0;i<pcm.length;i++)pcm[i]*=factor
    }
    buffer.getChannelData(0).set(pcm);
    if(recorded?.channels[1]) buffer.copyToChannel(new Float32Array(recorded.channels[1]),1);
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
    if (click) headroom(buffer.getChannelData(0));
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
      if (source.current === node) {
        stop();
        complete?.();
      }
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
      const normalized =
        (from + ((ctx.currentTime - start.current - from) % (to - from))) /
        buffer.duration;
      if (onFrame) onFrame(name, normalized, peak);
      else {
        setLevel(peak);
        setPosition(normalized);
      }
      frame.current = requestAnimationFrame(update);
    }
    update();
  }
  function playPcm(channels:Float32Array[],rate:number,name:string,loop=false,complete?:()=>void){
    play({notes:[],bpm:100,ppq:480,unit:4,beats:1},name,loop,undefined,false,complete,{channels,rate})
  }
  return { playing, play, playPcm, stop, position, level, deviceError };
}
