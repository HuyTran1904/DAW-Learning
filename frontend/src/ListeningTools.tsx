import { useEffect, useRef, useState } from "react";

export const matrices = {
  Gốc: [1, 0, 0, 1],
  Mid: [0.5, 0.5, 0.5, 0.5],
  Side: [0.5, -0.5, 0.5, -0.5],
} as const;
type Mode = keyof typeof matrices;

function connect(audio: HTMLAudioElement) {
  const context = new AudioContext();
  try {
    const split = context.createChannelSplitter(2);
    const merge = context.createChannelMerger(2);
    const gains = matrices["Gốc"].map((value, index) => {
      const node = context.createGain();
      node.gain.value = value;
      split.connect(node, index % 2);
      node.connect(merge, 0, Math.floor(index / 2));
      return node.gain;
    });
    merge.connect(context.destination);
    const input = context.createGain();
    input.channelCount = 2;
    input.channelCountMode = "explicit";
    input.connect(split);
    context.createMediaElementSource(audio).connect(input);
    return {
      context,
      update(mode: Mode, db: number) {
        const gain = 10 ** (db / 20);
        gains.forEach((param, i) => {
          param.setTargetAtTime(
            matrices[mode][i] * gain,
            context.currentTime,
            0.005,
          );
        });
      },
    };
  } catch (error) {
    void context.close();
    throw error;
  }
}

export function ListeningTools({
  slot,
  stereo,
  player,
  expanded,
}: {
  slot: string;
  stereo: boolean;
  player: () => HTMLAudioElement | undefined;
  expanded: boolean;
}) {
  const graph = useRef<ReturnType<typeof connect> | null>(null);
  const [mode, select] = useState<Mode>("Gốc");
  const [trim, setTrim] = useState(0);
  const [error, warn] = useState("");
  const [cue, mark] = useState<number | null>(null);
  useEffect(
    () => () => {
      if (graph.current) void graph.current.context.close();
      graph.current = null;
    },
    [],
  );
  function adjust(next: Mode, db: number) {
    const audio = player();
    if (!audio) return;
    warn("");
    try {
      const chain = (graph.current ??= connect(audio));
      if (chain.context.state === "suspended")
        void chain.context
          .resume()
          .catch(() =>
            warn("Chưa mở được đường nghe. Chọn lại WAV để về bản gốc."),
          );
      chain.update(next, db);
    } catch {
      warn(
        "Không mở được chế độ tách kênh. Thử lại trên Edge hoặc nghe trong Mixer.",
      );
      return;
    }
    select(next);
    setTrim(db);
  }
  return (
    <details className="listen91" open={expanded}>
      <summary>
        Đường nghe {slot} · {mode} · {trim} dB
      </summary>
      {stereo ? (
        <>
          <div
            className="snav"
            role="group"
            aria-label={"Tín hiệu nghe " + slot}
          >
            {(Object.keys(matrices) as Mode[]).map((m) => (
              <button
                type="button"
                key={m}
                aria-pressed={mode === m}
                onClick={() => adjust(m, trim)}
              >
                {m}
              </button>
            ))}
          </div>
          <small>
            Mid là mono (L + R) / 2. Side là (L − R) / 2 phát giống nhau ở hai
            tai để nghe riêng. Nếu L và R trùng nhau, Side im. Không tách riêng
            giọng.
          </small>
        </>
      ) : (
        <p>WAV một kênh. Cần tệp stereo để nghe Mid và Side.</p>
      )}
      <label>
        Giảm mức nghe {slot} · {trim} dB
        <input
          type="range"
          min={-24}
          max={0}
          step={0.5}
          value={trim}
          onChange={(ev) => adjust(mode, Number(ev.target.value))}
        />
      </label>
      <div className="snav">
        <button
          type="button"
          onClick={() => mark(player()?.currentTime ?? null)}
        >
          Nhớ điểm {slot}
        </button>
        <button
          type="button"
          disabled={cue === null}
          onClick={() => {
            const audio = player();
            if (!audio || cue === null) return;
            if (cue >= audio.duration)
              return warn("Chọn điểm trước khi hết tệp.");
            audio.currentTime = cue;
            void audio
              .play()
              .catch(() => warn("Chưa phát lại được. Thử WAV PCM."));
          }}
        >
          Nghe lại {slot}
          {cue !== null ? " từ " + cue.toFixed(2) + " s" : ""}
        </button>
        <button type="button" onClick={() => adjust("Gốc", 0)}>
          Trả gốc {slot} · 0 dB
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
      <small>
        Giảm bản nghe to hơn, kiểm cùng đoạn rồi đổi thứ tự. Cài đặt chỉ để nghe
        tại máy, không đổi WAV hay số đo. Khi so A/B hãy chọn cùng chế độ cho
        hai bản.
      </small>
    </details>
  );
}
