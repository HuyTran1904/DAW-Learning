import { useRef, useState } from "react";
import { answers, withFields, type Desk } from "./work16";

type Props = {
  desk: Desk;
  labels: string[];
  play: (i: number) => void;
  stop: () => void;
  heard: number;
  clear: () => void;
  context: string;
  error?: string;
};
export function BlindRound({
  desk,
  labels,
  play,
  stop,
  heard,
  clear,
  context,
  error,
}: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [order, setOrder] = useState([0, 1]);
  const [choice, choose] = useState("");
  const [note, write] = useState("");
  const [show, reveal] = useState(false);
  const result = answers(desk.data).blindNote;
  const names = order.map((i, j) => j + 1 + " = " + labels[i]).join(" · ");
  return (
    <>
      <button
        disabled={desk.reading || desk.busy}
        onClick={() => {
          stop();
          clear();
          choose("");
          write("");
          reveal(false);
          setOrder(
            crypto.getRandomValues(new Uint8Array(1))[0] % 2 ? [1, 0] : [0, 1],
          );
          dialog.current?.showModal();
        }}
      >
        Nghe ẩn tên
      </button>
      {result && (
        <details>
          <summary>Ghi chép lượt ẩn tên trước</summary>
          {result}
        </details>
      )}
      <dialog
        className="blind17"
        aria-label="Nghe ẩn tên"
        ref={dialog}
        onClose={stop}
        onKeyDown={(e) => {
          if (
            e.repeat ||
            e.ctrlKey ||
            e.metaKey ||
            e.altKey ||
            (e.target as Element).closest("input,select,textarea")
          )
            return;
          if (e.key === "1" || e.key === "2") {
            e.preventDefault();
            play(order[Number(e.key) - 1]);
          }
          if (e.key === " " && !(e.target as Element).closest("button")) {
            e.preventDefault();
            stop();
          }
        }}
      >
        <h2>Nghe cùng một câu</h2>
        <small data-heard={heard === 3 ? "both" : heard ? "one" : "none"}>
          {heard === 3
            ? "Đã phát có tín hiệu ở hai phương án"
            : "Để mỗi phương án phát một đoạn có tiếng. Nếu chưa được, kiểm tra tắt tiếng và chọn vùng khác."}{" "}
          Ứng dụng không biết mức loa thực tế.
        </small>
        <p>
          Nghe cả hai rồi chỉ ra chỗ thay đổi. Bạn thích cách nào là chuyện
          riêng, không có điểm cho sở thích.
        </p>
        <div className="workBar">
          {order.map((i, j) => (
            <button key={j} onClick={() => play(i)}>
              Nghe phương án {j + 1}
            </button>
          ))}
          <button onClick={stop}>Dừng lượt</button>
        </div>
        {error && <p role="alert">{error}</p>}
        <label>
          Chọn theo điều nghe được
          <select
            disabled={show}
            value={choice}
            onChange={(e) => choose(e.target.value)}
          >
            <option value="">Chọn sau khi nghe</option>
            {["Phương án 1", "Phương án 2", "Chưa phân biệt được"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </label>
        <label>
          Bạn nghe thấy gì, ở đâu?
          <input
            value={note}
            disabled={show}
            maxLength={400}
            onChange={(e) => write(e.target.value)}
          />
        </label>
        {show ? (
          <>
            <strong>{names}</strong>
            <p>
              Đối chiếu mô tả với vị trí bạn đã sửa. Nếu chưa rõ, thu ngắn đoạn
              và đổi thứ tự nghe.
            </p>
          </>
        ) : (
          <button
            className="action10"
            disabled={heard !== 3 || !note.trim() || !choice}
            onClick={() => {
              stop();
              reveal(true);
              desk.change(
                withFields(desk.data, {
                  blindNote: [context, names, choice, note].join(" · "),
                }),
              );
            }}
          >
            Hiện hai bản và ghi vào nháp
          </button>
        )}
        <button onClick={() => dialog.current?.close()}>Về bài đang làm</button>
      </dialog>
    </>
  );
}
