import { useEffect, useRef, useState, useMemo } from "react";
import {
  localVoice,
  second,
  vocalTasks,
  marked,
  vocalPair,
  type Task,
} from "./vocal10";
import { SyncedPlayer } from "./SyncedPlayer";
import { inspectPcm } from "./pcm10";
export function VoiceLab({ initial = "EQ" }: { initial?: Task }) {
  const [task, select] = useState<Task>(initial);
  const [a, first] = useState<Float32Array>(),
    [b, other] = useState<Float32Array>();
  const [at, mark] = useState(1);
  const pair = useMemo(
    () => (a ? vocalPair(task, a, second(task) ? b : undefined, at) : null),
    [task, a, b, at],
  );
  const audible =
    pair && pair.every((p) => inspectPcm(p.channels[0]).peak > 0.0001);
  const diff = useMemo(
    () =>
      pair
        ? inspectPcm(
            pair[0].channels[0].map((v, i) => v - pair[1].channels[0][i]),
          ).rms
        : 0,
    [pair],
  );
  return (
    <div className="grid10">
      <section className="source10">
        <h2>Đối chiếu giọng thu</h2>
        <label>
          Kỹ thuật
          <select
            value={task}
            onChange={(e) => {
              select(e.target.value as Task);
              other(undefined);
            }}
          >
            {Object.keys(vocalTasks).map((t) => (
              <option key={t}>{t}</option>
            ))}
          </select>
        </label>
        <p>{vocalTasks[task]}</p>
        <p>
          Dùng WAV riêng có quyền sử dụng. Cắt đúng hai giây cùng mốc trước khi
          chọn. Chỉ đọc hai giây đầu và gộp mono, giữ trong thẻ tới khi đóng
          phần này.
        </p>
        <Take name="Nguồn A" load={first} />
        {second(task) && (
          <Take key={task} name="Lượt thu thứ hai" load={other} />
        )}
        {marked(task) && (
          <label>
            Mốc · {at.toFixed(2)} s
            <input
              type="range"
              min=".15"
              max="1.85"
              step=".01"
              value={at}
              onChange={(e) => mark(+e.target.value)}
            />
          </label>
        )}
      </section>
      {!pair ? (
        <section className="source10">
          <h2>Chuẩn bị trước khi nghe</h2>
          <ol>
            <li>
              Chọn một câu có rõ cả phụ âm đầu lẫn đuôi chữ. Trong Playlist,
              đánh dấu đúng hai giây cần so.
            </li>
            <li>
              {second(task)
                ? "Xuất từng lượt thành hai WAV từ cùng vạch đầu, giữ khoảng im. Đặt bản gốc ở Nguồn A và lượt cần so ở ô thứ hai."
                : "Xuất giọng riêng thành một WAV. Nguồn A giữ nguyên đoạn đã đọc, B là ví dụ xử lý trên máy."}
            </li>
            <li>
              Đặt âm lượng nhỏ. Nghe trọn câu, sau đó lặp một chỗ ngắn để kiểm
              điều bạn vừa nhận thấy.
            </li>
          </ol>
          <small role="status">
            {a && second(task)
              ? "Đã có A, còn thiếu lượt thu thứ hai."
              : "Chọn WAV cho Nguồn A để bắt đầu."}{" "}
            Ứng dụng không tự nhận diện giọng hay chấm chất lượng thu.
          </small>
        </section>
      ) : !audible || diff < 1e-6 ? (
        <p>Chưa đo được khác biệt đáng kể. Đổi mốc hoặc nguồn rồi thử lại.</p>
      ) : (
        <SyncedPlayer
          key={task + at}
          pair={pair}
          preserve={marked(task) || task === "Nén"}
          explain={vocalTasks[task]}
        />
      )}
    </div>
  );
}
function Take({
  name,
  load,
}: {
  name: string;
  load: (x?: Float32Array) => void;
}) {
  const [status, say] = useState("");
  const version = useRef(0);
  useEffect(
    () => () => {
      version.current++;
    },
    [],
  );
  async function read(file?: File) {
    const id = ++version.current;
    load(undefined);
    say("");
    if (!file) return;
    say("Đang đọc…");
    try {
      const x = await localVoice(file);
      if (version.current !== id) return;
      load(x);
      say("Đã đọc trên máy.");
    } catch {
      if (id === version.current)
        say("Cần WAV 1–2 kênh tối đa 12 MB, có tín hiệu trong hai giây đầu.");
    }
  }
  return (
    <label>
      {name}
      <input
        type="file"
        accept=".wav"
        onChange={(e) => void read(e.target.files?.[0])}
      />
      <small aria-live="polite">{status}</small>
    </label>
  );
}
