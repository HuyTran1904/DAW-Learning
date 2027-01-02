import { Link } from "react-router-dom";
import { ArrowLeft, Check } from "lucide-react";
import type { Note, Result } from "./models";

interface TriadHeaderBarProps {
  bass: boolean;
  notes: Note[];
  ppq: number;
  status: string;
  busy: boolean;
  result: Result | null;
  onRetrySave: () => void;
  onSubmit: () => void;
}

const TRIAD_TARGETS = [
  { pitch: 60, vn: "Đô", en: "C4" },
  { pitch: 64, vn: "Mi", en: "E4" },
  { pitch: 67, vn: "Sol", en: "G4" },
] as const;

export function TriadHeaderBar({
  bass,
  notes,
  ppq,
  status,
  busy,
  result,
  onRetrySave,
  onSubmit,
}: TriadHeaderBarProps) {
  const targetLen = ppq * 2;
  const tol = Math.round(ppq * 0.08);

  const targetMatches = TRIAD_TARGETS.map((t) => {
    const found = notes.find((n) => n.pitch === t.pitch);
    const hasExactStartAndLen = Boolean(
      found &&
        Math.abs(found.tick) <= tol &&
        Math.abs(found.length - targetLen) <= tol,
    );
    return { ...t, present: Boolean(found), exact: hasExactStartAndLen };
  });

  const allThreePresent = targetMatches.every((m) => m.present);
  const allThreeExactLen =
    targetMatches.every((m) => m.exact) && notes.length === 3;

  return (
    <header className="trdHeaderBar" aria-label="Tiêu đề bài tập Piano Roll">
      <div className="trdHeaderLeft">
        <Link className="trdBackPill" to="/practice">
          <ArrowLeft aria-hidden="true" />
          <span>Luyện tập</span>
        </Link>

        <h1 className="trdHeaderTitle">
          {bass ? "Rút ngắn nốt bass" : "Dựng hợp âm Đô trưởng"}
        </h1>

        <span className="trdHeaderDesc">
          {bass
            ? "Cắt đuôi nốt La để không chồng lên Đô ở phách 2."
            : "Thêm Mi và Sol vào Đô cùng phách 1, dài 2 phách."}
        </span>

        {/* Live Chord Formula HUD (real-time checkPop feedback for C4 · E4 · G4 + 2 phách) */}
        {!bass && (
          <div
            className="trdChordHud"
            aria-label="Công thức hợp âm Đô trưởng mục tiêu"
          >
            {targetMatches.map((m) => (
              <span
                key={m.pitch}
                className={`trdHudPill${m.present ? " isMatched" : ""}`}
                title={`${m.vn} (${m.en}) · MIDI ${m.pitch}`}
              >
                <span>
                  {m.vn} <small className="studioMono">({m.en})</small>
                </span>
                {m.present && (
                  <Check className="trdHudCheck" aria-hidden="true" />
                )}
              </span>
            ))}
            <span
              className={`trdHudPill isLenPill studioMono${allThreeExactLen ? " isMatched" : allThreePresent ? " isAlmost" : ""}`}
              title={`Độ dài mục tiêu: 2.0 phách (${targetLen} ticks)`}
            >
              <span>2 phách</span>
              {allThreeExactLen && (
                <Check className="trdHudCheck" aria-hidden="true" />
              )}
            </span>
          </div>
        )}
      </div>

      <div className="trdHeaderRight">
        {status ? (
          <span className="trdSavePill studioMono" role="status">
            {status}
          </span>
        ) : (
          <span className="srOnlyStatus" role="status">
            {status}
          </span>
        )}

        {status === "Chưa lưu" && (
          <button
            type="button"
            className="trdQuietBtn"
            onClick={onRetrySave}
          >
            Thử lưu lại
          </button>
        )}

        <details className="trdHintPop">
          <summary>Gợi ý FL</summary>
          <p>
            {bass
              ? "Trong Piano Roll, kéo mép phải nốt MIDI 33 về đúng phách 2."
              : "Trong Piano Roll, đặt 3 nốt Đô (60), Mi (64) và Sol (67) ở đầu phách 1, kéo dài đúng 2 phách (2 × PPQ)."}{" "}
            Click phải lên nốt lệch để xóa nhanh. Dung sai ±10 ms.
          </p>
        </details>

        {!result && (
          <button
            type="button"
            className="trdPrimaryCta"
            disabled={
              busy || status === "Chưa lưu" || status.startsWith("Tab khác")
            }
            onClick={onSubmit}
          >
            Kiểm tra bài
          </button>
        )}
      </div>
    </header>
  );
}
