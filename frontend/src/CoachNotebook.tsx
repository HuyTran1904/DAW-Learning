import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { request } from "./http";
import { last } from "./studyMemory";
import type { Analysis, DeepLesson, RecordEntry, StudyLog } from "./models";

type RecordContext = {
  lesson: DeepLesson;
  history: RecordEntry[];
  entry: StudyLog;
};
export function CoachNotebook({
  data,
  genre,
  previous,
}: {
  data?: Analysis;
  genre: string;
  previous?: string;
}) {
  const [recent] = useState(last);
  const [context, set] = useState<RecordContext>();
  const [notice, say] = useState("");
  const [depth, level] = useState(0);
  const [tempo, setTempo] = useState("");
  const [key, setKey] = useState("");
  const generation = useRef(0);
  async function read() {
    const id = ++generation.current;
    say("Đang đọc sổ…");
    try {
      const rows = await request<RecordEntry[]>(
        "self/read",
        "POST",
        recent.book,
      );
      const history = rows.filter((r) => r.entry.unit === recent.id);
      const entry = history.at(-1)?.entry;
      if (!entry || entry.version !== 91) throw Error();
      const lesson = await request<DeepLesson>("self/lesson/" + recent.id);
      if (generation.current === id) {
        set({ lesson, history, entry });
        say("");
      }
    } catch {
      if (generation.current === id)
        say(
          "Chưa đọc được lượt học 9.1 trong thư viện này. Hãy kiểm tra lại sổ.",
        );
    }
  }
  if (!recent.book) return null;
  const e = context?.entry,
    d = context?.lesson;
  const item = d?.steps[e?.step ?? 0];
  const problem = d?.problems.find((p) => p.sign === e?.observation);
  const bpm = Number(tempo);
  return (
    <details
      onToggle={(ev) => {
        if (ev.currentTarget.open) void read();
        else {
          generation.current++;
          set(undefined);
          say("");
        }
      }}
    >
      <summary>Coach ngoại tuyến · đối chiếu sổ {recent.id}</summary>
      {notice && <p>{notice}</p>}
      {e && d && item && context && (
        <>
          <p>
            Chỉ dùng sổ và quy tắc trên máy. Đoạn phân tích trong Studio có thể
            thuộc bản khác. Các ô dưới chỉ dùng cho lần đối chiếu này.
          </p>
          <div className="tools">
            <label>
              Độ sâu
              <select value={depth} onChange={(ev) => level(+ev.target.value)}>
                <option value="0">Đơn giản</option>
                <option value="1">Chi tiết</option>
                <option value="2">Chuyên sâu</option>
              </select>
            </label>
            <label>
              BPM bạn ghi
              <input
                type="number"
                min={20}
                max={300}
                value={tempo}
                onChange={(ev) => setTempo(ev.target.value)}
              />
            </label>
            <label>
              Giọng bạn ghi
              <input
                maxLength={25}
                value={key}
                onChange={(ev) => setKey(ev.target.value)}
              />
            </label>
          </div>
          <ol>
            <li>
              <b>Vấn đề hiện tại</b>
              <p>
                {d.problem} {genre || e.style}
              </p>
            </li>
            <li>
              <b>Nguyên nhân có thể</b>
              <p>
                {problem
                  ? problem.sign + " · " + problem.test
                  : "Chưa có mô tả lỗi trùng khớp. Kiểm tra bước đang làm trước khi suy đoán."}
              </p>
            </li>
            <li>
              <b>Bằng chứng</b>
              <p>
                {context.history.length} lượt lưu · gợi ý mức {e.help} ·{" "}
                {e.marker || "chưa ghi mốc"}.
              </p>
              {e.files.length ? (
                e.files.map((f) => (
                  <p key={f.slot}>
                    Sổ · {f.slot} · {f.seconds.toFixed(2)} s · {f.rate} Hz ·
                    đỉnh mẫu {f.peak.toFixed(4)} / 1
                  </p>
                ))
              ) : (
                <p>Chưa có số đo WAV trong lượt này.</p>
              )}
              {data && (
                <p>
                  Studio · {data.evidence} {data.limitation}
                </p>
              )}
              {depth > 0 && e.timing && (
                <p>
                  Ghi nhận trong sổ, cần kiểm lại nguồn ·{" "}
                  {e.timing.slice(0, 480)}
                </p>
              )}
              <p>{d.limit}</p>
            </li>
            <li>
              <b>Thao tác trong FL Studio</b>
              <p>{item.action}</p>
              {depth > 0 && <p>{item.undo}</p>}
            </li>
            <li>
              <b>Nghe và kiểm lại</b>
              <p>
                {item.check}{" "}
                {tempo && bpm >= 20 && bpm <= 300
                  ? "Ở nhịp độ bạn ghi, một nốt đen dài khoảng " +
                    Math.round(60000 / bpm) +
                    " ms."
                  : ""}{" "}
                {key &&
                  "Thử kiểm nốt nghỉ theo giọng bạn ghi " +
                    key +
                    ". Tai người quyết định độ ổn định."}
              </p>
              {depth > 0 && <p>{d.compare}</p>}
              {depth === 2 && (
                <p>
                  {d.exception} {d.recheck}
                </p>
              )}
            </li>
            <li>
              <b>Bài tiếp theo</b>
              <p>{e.independent ? d.week : e.help ? d.recall : d.vary}</p>
              <Link state={{ resumeStudy: true }} to={"/learn/self/" + d.id}>
                Mở lại bước trong sổ
              </Link>
            </li>
          </ol>
          {previous && <p>Đối chiếu với câu trả lời trước · {previous}</p>}
        </>
      )}
    </details>
  );
}
