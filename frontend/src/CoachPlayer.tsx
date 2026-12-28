import { useEffect, useMemo, useRef, useState } from "react";
import { PitchTimeline } from "./PitchTimeline";
import { RhythmTimeline } from "./RhythmTimeline";
import { beatWindow, beatWav, playbackPosition } from "./rhythmLoop";
import { ArrangementTimeline } from "./ArrangementTimeline";
import { VoiceGuide } from "./VoiceGuide";
import type { CoachClip } from "./models";

const BLIND_DECOR_BARS = Array.from(
  { length: 48 },
  (_, i) => 6 + Math.round((Math.sin(i * 0.72) * 0.5 + 0.5) * 14),
);

// Coach previews are little-endian WAVE_FORMAT_IEEE_FLOAT. Read real peaks,
// including both channels so an inverted stereo pair never looks silent.
function analyze(clip: CoachClip) {
  const raw = Uint8Array.from(atob(clip.wav), (c) => c.charCodeAt(0));
  const view = new DataView(raw.buffer);
  const peaks = [new Float32Array(360)];
  let energy = 0,
    count = 0;
  for (let p = 12; p + 8 <= raw.length;) {
    const size = view.getUint32(p + 4, true);
    if (p + 8 + size > raw.length) break;
    if (view.getUint32(p) === 0x666d7420 && size >= 4 && view.getUint16(p + 10, true) === 2) {
      peaks[1] = new Float32Array(360);
    }
    if (view.getUint32(p) === 0x64617461) {
      for (let j = 0; j + 4 <= size; j += 4) {
        const sample = view.getFloat32(p + 8 + j, true);
        const channel = peaks[count % peaks.length];
        const frame = Math.floor(count / peaks.length);
        const i = Math.floor((frame * channel.length * peaks.length * 4) / size);
        channel[i] = Math.max(channel[i], Math.abs(sample));
        energy += sample * sample;
        count++;
      }
      break;
    }
    p += 8 + size + (size % 2);
  }
  return {
    raw: clip.rhythm || clip.revision ? raw : undefined,
    rms: count ? Math.sqrt(energy / count) : 0,
    shapes: peaks.map((channel) => Array.from(channel, (x, i) =>
      x ? "M" + i + " " + (30 - 29 * x) + "v" + 58 * x : "",
    ).join(" ")),
  };
}

export function CoachPlayer({
  clips,
  range,
  stop,
  say,
  blind = false,
  onHeard,
  cue,
}: {
  cue?: number;
  clips: CoachClip[];
  range: number[];
  stop?: () => void;
  say: (s: string) => void;
  blind?: boolean;
  onHeard?: (index: number) => void;
}) {
  const data = useMemo(() => clips.map(analyze), [clips]);
  const [index, select] = useState(0);
  const [speed, changeSpeed] = useState(1);
  const [loop, repeat] = useState(false);
  const [match, level] = useState(false);
  const [position, seek] = useState(0);
  const [showSteps, reveal] = useState(true);
  const [compareBeats, setCompareBeats] = useState(false);
  const [repeatBeat, setRepeatBeat] = useState(false);
  const windowRef = useRef<[number, number] | null>(null);
  const frame = useRef<number | null>(null);
  const { grid, score } = clips[index];
  const stereo = data[index].shapes.length === 2;
  const arrangement = blind ? null : clips[index].arrangement;
  const pitchMaps = useMemo(() => blind ? [] : clips.map((clip) => clip.pitches ?? []), [blind, clips]);
  const pitches = pitchMaps[index];
  const rhythm = blind ? null : clips[index].rhythm;
  const rhythmPair = useMemo(() => {
    if (blind || clips.length !== 2 || !clips[0].rhythm || !clips[1].rhythm ||
        clips[0].rhythm.bpm !== clips[1].rhythm.bpm) return null;
    return [clips[0].rhythm, clips[1].rhythm];
  }, [clips, blind]);
  const lanes = useMemo(() => rhythmPair
    ? [...new Set(rhythmPair.flatMap(map => map.hits.map(h => h.hz ?? 0)))].sort((a, b) => a - b)
    : undefined, [rhythmPair]);
  const harmony = blind ? null : clips[index].harmony;
  const divisions = harmony && harmony.length > 8 && harmony.every((label, i) => label === String(i))
    ? harmony.length - 1 : 0;
  const steps = grid?.steps ?? score?.melody.length ?? harmony?.length ?? 0;
  const player = useRef<HTMLAudioElement | null>(null);
  const length = range[1] - range[0];
  const regionRate = rhythmPair && rhythm ? rhythm.bpm :
    !blind && clips[index].revision && harmony?.length ? 60*harmony.length/length : 0;
  const currentStep = steps
    ? Math.min(steps - 1, Math.floor((position * steps) / length))
    : -1;
  const target = Math.min(...data.filter((x) => x.rms > 0).map((x) => x.rms));
  const gain = (i: number) =>
    (blind || match) && data[i].rms > 0 ? target / data[i].rms : 1;
  useEffect(() => {
    function halt() {
      if (frame.current !== null) cancelAnimationFrame(frame.current);
      frame.current = null;
      const audio = player.current;
      player.current = null;
      if (audio) {
        audio.pause();
        audio.removeAttribute("src");
        audio.load();
      }
    }
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") {
        halt();
        seek(0);
        say("Đã dừng");
      }
    }
    window.addEventListener("stopcoach", halt);
    window.addEventListener("keydown", escape);
    return () => {
      window.removeEventListener("stopcoach", halt);
      window.removeEventListener("keydown", escape);
      halt();
    };
  }, [say]);
  function move(time: number) {
    if (repeatBeat && regionRate) {
      const [start] = beatWindow(time, regionRate, length);
      if (time >= length) time = start;
      if (player.current && start !== windowRef.current?.[0]) {
        listen(index, time);
        return;
      }
    }
    seek(time);
    if (player.current) player.current.currentTime = time - (windowRef.current?.[0] ?? 0);
  }
  function toggleBeat(enabled: boolean) {
    setRepeatBeat(enabled);
    if (player.current && !player.current.paused) listen(index, undefined, enabled);
    else window.dispatchEvent(new Event("stopcoach"));
  }
  function listen(i: number, from?: number, oneBeat = repeatBeat) {
    const previous = player.current;
    const time = from ?? (previous && !previous.ended ? playbackPosition(previous.currentTime, windowRef.current) : position);
    const cursor = time >= length ? 0 : time;
    let wav = clips[i].wav;
    let segment: [number, number] | null = null;
    if (oneBeat && regionRate) {
      const windowRange = beatWindow(cursor, regionRate, length);
      const raw = data[i].raw;
      try {
        if (!raw) throw Error();
        wav = beatWav(raw, windowRange);
        segment = windowRange;
      } catch {
        window.dispatchEvent(new Event("stopcoach"));
        setRepeatBeat(false);
        say("Không tách được phách. Hãy thử nghe cả đoạn.");
        return;
      }
    }
    window.dispatchEvent(new Event("stopcoach"));
    stop?.();
    const audio = new Audio("data:audio/wav;base64," + wav);
    windowRef.current = segment;
    player.current = audio;
    audio.loop = oneBeat || loop;
    audio.playbackRate = speed;
    audio.volume = gain(i);
    audio.currentTime = cursor - (segment?.[0] ?? 0);
    seek(cursor);
    select(i);
    let reported = false;
    audio.ontimeupdate = () => {
      if (player.current !== audio) return;
      seek(Math.min(length, playbackPosition(audio.currentTime, segment)));
      if (!onHeard || reported) return;
      let duration = 0;
      for (let j = 0; j < audio.played.length; j++)
        duration += audio.played.end(j) - audio.played.start(j);
      if (duration >= .25) {
        reported = true;
        onHeard(i);
      }
    };
    if (clips[i].grid || clips[i].score || clips[i].harmony || clips[i].arrangement || clips[i].rhythm || clips[i].pitches) {
      const tick = () => {
        if (player.current !== audio || audio.paused || audio.ended) return;
        seek(playbackPosition(audio.currentTime, segment));
        frame.current = requestAnimationFrame(tick);
      };
      audio.onplaying = () => {
        if (player.current !== audio) return;
        if (frame.current !== null) cancelAnimationFrame(frame.current);
        tick();
      };
    }
    audio.onended = () => {
      if (player.current === audio) {
        seek(0);
        say("Đã nghe hết mốc");
      }
    };
    void audio
      .play()
      .then(() => {
        if (player.current === audio) say("Đang nghe " + clips[i].name);
      })
      .catch(() => {
        if (player.current === audio) say("Không phát được. Hãy thử lại.");
      });
  }

  const progressRatio = length > 0 ? Math.min(1, Math.max(0, position / length)) : 0;

  return (
    <div className={"coachPlayer atelierCoachPlayer" + (blind ? " blindPlayer" : "")}>
      {(grid || score) && <p className="beatPrompt">{grid?.prompt ?? score?.prompt}</p>}

      <div className="atelierPlayerTopBar">
        {/* Non-button white play orb so first <button> inside .coachPlayer remains clips[0] ("Mẫu A")! */}
        <span
          role="presentation"
          aria-hidden="true"
          className="atelierWhitePlayOrb"
          onClick={() => listen(index)}
        >
          ▶
        </span>

        {blind && (
          <div className="blindPulseWave" aria-hidden="true">
            {BLIND_DECOR_BARS.map((h, idx) => {
              const lit = idx / BLIND_DECOR_BARS.length <= progressRatio;
              return (
                <span
                  key={idx}
                  className={"pulseBar" + (lit ? " lit" : "")}
                  style={{ height: `${h}px` }}
                />
              );
            })}
          </div>
        )}

        <div className="tools atelierClipBtnCluster">
          {clips.map((clip, i) => (
            <button
              key={clip.name}
              className={blind ? "blindLockClipBtn" : "guidedClipBtn"}
              aria-pressed={index === i}
              onClick={() => listen(i)}
            >
              {clip.name}
            </button>
          ))}
          {cue!==undefined&&clips.map((clip,i)=><button key={"mark"+i} onClick={()=>listen(i,Math.max(0,cue-.25))}>
            Nghe {clip.name.charAt(0)} quanh {cue.toFixed(3)} s
          </button>)}
          <button
            onClick={() => {
              window.dispatchEvent(new Event("stopcoach"));
              seek(0);
              say("Đã dừng");
            }}
          >
            Dừng nghe
          </button>
        </div>
      </div>

      {pitches?.[0]?.length > 0 && (
        <div className="beatGuide">
          <div className="tools">
            <label>
              <input type="checkbox" checked={showSteps} onChange={(e) => reveal(e.target.checked)} />
              Hiện đường cao độ
            </label>
          </div>
          {showSteps && <PitchTimeline lanes={pitches} all={pitchMaps} position={position} length={length} move={move} />}
        </div>
      )}
      {rhythm && (
        <div className="beatGuide">
          <div className="tools">
            <label>
              <input type="checkbox" checked={showSteps} onChange={(e) => reveal(e.target.checked)} />
              Hiện sơ đồ nhịp
            </label>
            {showSteps && rhythmPair && (
              <label>
                <input type="checkbox" checked={compareBeats} onChange={e => setCompareBeats(e.target.checked)} />
                So sánh từng phách
              </label>
            )}
            {showSteps && <span>{rhythm.bpm} BPM · Mỗi số là một mốc trầm{!compareBeats && " · Chọn phách để tua"}</span>}
          </div>
          {showSteps && (compareBeats && rhythmPair ? (
            <div className="rhythmPair">
              <p>Chọn một phách để nghe từ đó. Chọn cùng số ở hàng kia để nghe lại từ đúng mốc.</p>
              {rhythmPair.map((map, i) => (
                <RhythmTimeline key={i} map={map} position={position} length={length}
                  move={time => listen(i, time)} lanes={lanes} sample={i ? "B" : "A"} selected={index === i} />
              ))}
            </div>
          ) : (
            <RhythmTimeline map={rhythm} position={position} length={length} move={move} lanes={lanes} />
          ))}
        </div>
      )}
      {arrangement && (
        <div className="beatGuide">
          <div className="tools">
            <label>
              <input type="checkbox" checked={showSteps} onChange={(e) => reveal(e.target.checked)} />
              Hiện sơ đồ bố cục
            </label>
            {showSteps && <span>{arrangement.bpm} BPM · Chọn ô để tua · Chiều cao so với đỉnh của từng bè</span>}
          </div>
          {showSteps && <ArrangementTimeline guide={arrangement} position={position} length={length} move={move} />}
        </div>
      )}
      {harmony && (
        <div className="beatGuide">
          <div className="tools">
            <label>
              <input
                type="checkbox"
                checked={showSteps}
                onChange={(e) => reveal(e.target.checked)}
              />
              {divisions ? "Hiện bậc trong quãng tám" : "Hiện nốt và hợp âm"}
            </label>
            {showSteps && (divisions ? (
              <span>
                Mỗi bước {Number((1200 / divisions).toFixed(2)).toLocaleString("vi-VN")} cent · Chọn bậc để tua
              </span>
            ) : <span>Chọn ô để tua{harmony.includes("–") && " · Dấu gạch là ngân tiếp"}</span>)}
          </div>
          {showSteps && (
            <div
              className="beatSteps harmonySteps"
              role="group"
              aria-label={divisions ? "Bậc theo thời gian" : "Nốt và hợp âm theo thời gian"}
            >
              {harmony.map((name, i) => (
                <button
                  type="button"
                  key={i}
                  aria-label={divisions ? `Bậc ${name} trên ${divisions}` :
                    `Ô ${i + 1} · ${name === "–" ? "Ngân" : name === "·" ? "Nghỉ" : name}`}
                  aria-current={i === currentStep ? "step" : undefined}
                  onClick={() => move(i * length / steps)}
                >
                  {!divisions && <span>{i + 1}</span>}
                  <strong>{name}</strong>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
      {score && (
        <div className="beatGuide">
          <div className="tools">
            <label>
              <input
                type="checkbox"
                checked={showSteps}
                onChange={(e) => reveal(e.target.checked)}
              />
              Hiện nốt hai bè
            </label>
            {showSteps && (
              <span>
                <span className="beatAccent">Trên · Giai điệu</span>{"　"}
                <span className="beatLow">Dưới · Bè nền</span>{"　"}
                Ngân = giữ nốt cũ · Chọn cột để tua
              </span>
            )}
          </div>
          {showSteps && (
            <VoiceGuide
              score={score}
              current={currentStep}
              onSeek={(i) => move(i * length / steps)}
            />
          )}
        </div>
      )}
      {grid && (
        <div className="beatGuide">
          <div className="tools">
            <label>
              <input
                type="checkbox"
                checked={showSteps}
                onChange={(e) => reveal(e.target.checked)}
              />
              Hiện lưới nhịp
            </label>
            {showSteps && (
              <span>
                <span className="beatLow">●</span> Tiếng trầm　<span className="beatAccent">◆</span> Điểm nhấn　·　Chọn bước để tua
              </span>
            )}
          </div>
          {showSteps && (
            <div className="beatSteps" role="group" aria-label="Các bước của mẫu nhịp">
              {Array.from({ length: grid.steps }, (_, i) => {
                const low = i % grid.every === 0;
                const hit = grid.accents.includes(i + 1);
                return (
                  <button
                    key={i}
                    type="button"
                    aria-current={currentStep === i ? "step" : undefined}
                    aria-label={`Bước ${i+1}${low ? ", tiếng trầm" : ""}${hit ? ", điểm nhấn" : ""}${!low && !hit ? ", nghỉ" : ""}`}
                    onClick={() => move(i * length / grid.steps)}
                  >
                    <span>{i + 1}</span>
                    <span aria-hidden="true" className="beatLow">{low && "●"}</span>
                    <span aria-hidden="true" className="beatAccent">{hit && "◆"}</span>
                  </button>
                );
              })}
            </div>
          )}
        </div>
      )}
      {!blind && stereo && (
        <div className="channelKey">
          <span>Trên · Trái</span>
          <span>Dưới · Phải</span>
          Nên dùng tai nghe stereo
        </div>
      )}
      {!blind && (
        <svg
          viewBox="0 0 360 60"
          preserveAspectRatio="none"
          role="img"
          aria-label={"Dạng sóng " + clips[index].name}
        >
          {data[index].shapes.map((shape, channel) => (
            <g key={channel} transform={stereo ? `translate(0 ${channel * 30}) scale(1 .5)` : undefined}>
              <path d="M0 30H360" stroke="#728599" strokeWidth={stereo ? 1 : .35} />
              <path d={shape} stroke={channel ? "#e8cb9a" : "currentColor"} strokeWidth=".85" />
            </g>
          ))}
          <path
            d={"M" + (position / length) * 360 + " 0v60"}
            stroke="#ffffff"
            strokeWidth="1.5"
          />
        </svg>
      )}
      <input
        aria-label="Vị trí trong đoạn nghe"
        type="range"
        min={0}
        max={length}
        step={0.001}
        value={position}
        onChange={(e) => move(Number(e.target.value))}
      />
      <div className="tools">
        <small>{(range[0] + position).toFixed(3)} s</small>
        <label>
          Tốc độ nghe{" "}
          <select
            value={speed}
            onChange={(e) => {
              const value = Number(e.target.value);
              changeSpeed(value);
              if (player.current) player.current.playbackRate = value;
            }}
          >
            {[0.5, 0.75, 1, 1.25].map((n) => (
              <option key={n} value={n}>
                {n}×
              </option>
            ))}
          </select>
        </label>
        <label>
          <input
            type="checkbox"
            checked={loop && !repeatBeat}
            disabled={repeatBeat}
            onChange={(e) => {
              repeat(e.target.checked);
              if (player.current) player.current.loop = e.target.checked;
            }}
          />
          Lặp đoạn
        </label>
        {!!regionRate && !rhythmPair && (
          <label><input type="checkbox" checked={repeatBeat} onChange={e=>toggleBeat(e.target.checked)} /> Lặp ô đang nghe</label>
        )}
        {rhythmPair && rhythm && (
          <label>
            <input type="checkbox" checked={repeatBeat} onChange={e => toggleBeat(e.target.checked)} />
            Lặp riêng phách
          </label>
        )}
        {!blind && (
          <>
            <label>
              <input
                type="checkbox"
                checked={match}
                onChange={(e) => {
                  level(e.target.checked);
                  if (player.current)
                    player.current.volume =
                      e.target.checked && data[index].rms
                        ? target / data[index].rms
                        : 1;
                }}
              />
              Cân RMS khi nghe
            </label>
            <span>
              {data[index].rms
                ? "Hệ số nghe × " + gain(index).toFixed(3)
                : "Im lặng · không bù mức"}
            </span>
          </>
        )}
      </div>
    </div>
  );
}
