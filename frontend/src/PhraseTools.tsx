import { useState } from "react";
import { arrangePiece, type Part } from "./foundationScore";
import type { Playback } from "./audio";
import type { PieceData, PieceBar } from "./models";

type Props = {
  data: PieceData;
  previous?: PieceData;
  update: (x: Partial<PieceBar>) => void;
  patch: (x: Partial<PieceData>) => void;
  listen: (score: Playback, id: string) => void;
};
export function PhraseTools({
  data: d,
  previous,
  update,
  patch,
  listen,
}: Props) {
  const i = d.cursor,
    b = d.bars[i],
    at = (d.transition ?? 9) - 2;
  const [mode, set] = useState(0);
  const tracks: [Part, string][] = [
    ["kick", "Kick riêng"],
    ["bass", "Bass riêng"],
    ["pair", "Kick + bass"],
    ["chords", "Nền đệm"],
    ["bottom", "Bè đáy"],
    ["melody", "Giai điệu"],
  ];
  const hits = b.bass.flatMap((n, j) =>
    n && b.kick & (1 << j) ? [j + 1] : [],
  );
  const next = d.bars[i + 1];
  const repeat =
    i <= 12 &&
    [b, next].some((x) => x.melody.some(Boolean)) &&
    d.bars
      .slice(i + 2, i + 4)
      .every((x) => !x.melody.some(Boolean) && x.clip?.layer !== "line");
  const root = b.harmony;
  const ending = (n: number) => [...b.melody.slice(0, 3), n];
  const compare = (passing: boolean) => [
    root,
    1 + ((root - 1 + (passing ? 1 : 0)) % 7),
    1 + ((root + 1) % 7),
    b.melody[3],
  ];
  function audition(melody: number[], name: string) {
    listen(arrangePiece({ ...d, bars: [{ ...b, melody }] }, 0, 1), name);
  }
  return (
    <>
      <div className="fd-row">
        {["Đệm và bass", "Mô-típ", "Chuyển phần"].map((s, j) => (
          <button key={s} aria-pressed={j === mode} onClick={() => set(j)}>
            {s}
          </button>
        ))}
      </div>
      <p>Nghe từ ô {i + 1} · tối đa hai ô</p>
      <div className="fd-row">
        {tracks.map(([part, title]) => (
          <button
            key={part}
            onClick={() =>
              listen(arrangePiece(d, i, Math.min(2, 16 - i), part), title)
            }
          >
            {title}
          </button>
        ))}
      </div>
      {mode === 0 && (
        <>
          <div className="fd-row">
            <label>
              Thế đảo nền lưới
              <select
                disabled={!root}
                value={b.inversion ?? 0}
                onChange={(e) => update({ inversion: +e.target.value })}
              >
                <option value={0}>Gốc</option>
                <option value={1}>Đảo một</option>
                <option value={2}>Đảo hai</option>
              </select>
            </label>
            <label>
              Nhấn trống ở phách
              <select
                value={b.accent ?? 0}
                onChange={(e) => update({ accent: +e.target.value })}
              >
                {[0, 1, 2, 3, 4].map((j) => (
                  <option
                    key={j}
                    value={j}
                    disabled={!!j && !((b.kick | b.clap) & (1 << (j - 1)))}
                  >
                    {j || "Không nhấn thêm"}
                  </option>
                ))}
              </select>
            </label>
            <button
              disabled={!root || !b.kick}
              onClick={() =>
                update({
                  bass: [0, 1, 2, 3].map((j) => (b.kick & (1 << j) ? root : 0)),
                })
              }
            >
              Thay bass bằng gốc theo kick
            </button>
          </div>
          <p>
            Ô {i + 1} · Kick và bass cùng vào trên lưới ở phách{" "}
            {hits.join(", ") || "—"}. Đó là vị trí trùng, hãy nghe trước khi
            sửa.
          </p>
          <small>
            Đặt hợp âm và kick ở Lưới. Sau khi thử gốc, đổi một nốt bass để dẫn
            vào ô sau.
          </small>
        </>
      )}
      {mode === 1 && (
        <>
          <p>
            Viết giai điệu ở hai ô đầu trên lưới. Chép nhịp vào hai ô trống rồi
            đổi nốt kết của câu đáp.
          </p>
          <button
            disabled={!repeat}
            onClick={() =>
              patch({
                bars: d.bars.map((x, j) =>
                  j === i + 2 || j === i + 3
                    ? { ...x, melody: d.bars[j - 2].melody }
                    : x,
                ),
                cursor: i + 3,
              })
            }
          >
            Nhắc hai ô vào {i + 3}–{i + 4}
          </button>
          <div className="fd-row">
            {[1, 2].map((n) => (
              <button key={n} onClick={() => audition(ending(n), "Kết " + n)}>
                Thử kết bậc {n}
              </button>
            ))}
            {[1, 2].map((n) => (
              <button key={n} onClick={() => update({ melody: ending(n) })}>
                Giữ kết bậc {n}
              </button>
            ))}
          </div>
          <p>
            So nốt ở phách hai trên nền đã chọn. Nghe xem kết nào còn muốn đi
            tiếp rồi ghi lý do ở Sửa và xuất.
          </p>
          <div className="fd-row">
            {[false, true].map((pass) => (
              <button
                disabled={!root || root > 5}
                key={String(pass)}
                onClick={() => audition(compare(pass), "Thử " + Number(pass))}
              >
                {pass ? "Thử nốt lướt" : "Thử nốt thuộc hợp âm"}
              </button>
            ))}
          </div>
          <small>Chọn nền bậc 1–5 để thử trong cùng quãng tám.</small>
        </>
      )}
      {mode === 2 && (
        <>
          <label>
            Phần sau bắt đầu ở ô
            <select
              value={d.transition ?? 9}
              onChange={(e) => patch({ transition: +e.target.value })}
            >
              {d.bars.slice(1).map((_, n) => (
                <option key={n}>{n + 2}</option>
              ))}
            </select>
          </label>
          <div className="fd-row">
            <button
              disabled={!previous}
              onClick={() =>
                previous && listen(arrangePiece(previous, at, 2), "A gần")
              }
            >
              A qua điểm chuyển
            </button>
            <button onClick={() => listen(arrangePiece(d, at, 2), "B gần")}>
              B qua điểm chuyển
            </button>
          </div>
          <p>
            So cùng hai ô ở bản lưu và bản đang viết. Nghe trọn cả hai bằng 1 và
            2 trước khi tự kiểm.
          </p>
        </>
      )}
    </>
  );
}
