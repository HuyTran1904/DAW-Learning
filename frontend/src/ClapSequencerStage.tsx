import { useRef } from "react";
import { ChevronLeft, ChevronRight, Play, Square } from "lucide-react";
import type { Score } from "./models";

const BEAT_GROUPS = [
  { id: 0, title: "Phách 1", range: "1–4", steps: [0, 1, 2, 3], role: "odd" },
  { id: 1, title: "Phách 2 · Clap 1", range: "5–8", steps: [4, 5, 6, 7], role: "clap1" },
  { id: 2, title: "Phách 3", range: "9–12", steps: [8, 9, 10, 11], role: "odd" },
  { id: 3, title: "Phách 4 · Clap 2", range: "13–16", steps: [12, 13, 14, 15], role: "clap2" },
] as const;

interface ClapSequencerStageProps {
  score: Score;
  targetScore: Score;
  previousScore?: Score;
  current: number;
  drag?: number;
  playing: string;
  playheadStep: number;
  countBeats: boolean;
  earCheck: boolean;
  busy: boolean;
  status: string;
  deviceError: string;
  canUndo: boolean;
  canRedo: boolean;
  canSubmit: boolean;
  stepSize: number;
  clap2Index: number;
  onPlayMine: () => void;
  onPlayTarget: () => void;
  onPlayPrevious: () => void;
  onToggleCountBeats: () => void;
  onShift: (nextStep: number) => void;
  onPreviewPad: (track: "Kick" | "Clap") => void;
  onDragPreview: (stepIndex?: number) => void;
  onUndo: () => void;
  onRedo: () => void;
  onResetDraft: () => void;
  onRetrySave: () => void;
  onReloadPage: () => void;
  onSubmit: () => void;
}

export function ClapSequencerStage({
  score,
  previousScore,
  current,
  drag,
  playing,
  playheadStep,
  countBeats,
  earCheck,
  busy,
  status,
  deviceError,
  canUndo,
  canRedo,
  canSubmit,
  stepSize,
  clap2Index,
  onPlayMine,
  onPlayTarget,
  onPlayPrevious,
  onToggleCountBeats,
  onShift,
  onPreviewPad,
  onDragPreview,
  onUndo,
  onRedo,
  onResetDraft,
  onRetrySave,
  onReloadPage,
  onSubmit,
}: ClapSequencerStageProps) {
  const dragActiveRef = useRef(false);
  const dragStepRef = useRef<number | undefined>(undefined);
  const gridRef = useRef<HTMLDivElement>(null);

  const activeClapStep = drag ?? current;
  const offsetSteps = activeClapStep - 12;
  const msPerStep = Math.round(15000 / (score.bpm || 100));
  const offsetMs = offsetSteps * msPerStep;
  const isLockedBeat4 = activeClapStep === 12;
  const liveBeatNumber =
    playheadStep >= 0 ? Math.floor(playheadStep / 4) + 1 : null;

  function resolveStepFromClientX(clientX: number, clientY: number): number | null {
    const hit = document.elementFromPoint(clientX, clientY);
    const btn = hit?.closest<HTMLElement>("[data-clap-step]");
    if (btn) {
      const idx = Number(btn.dataset.clapStep);
      if (Number.isInteger(idx) && idx >= 0 && idx <= 15) return idx;
    }
    const grid = gridRef.current;
    if (!grid) return null;
    const rect = grid.getBoundingClientRect();
    if (rect.width <= 0) return null;
    const ratio = Math.max(0, Math.min(0.9999, (clientX - rect.left) / rect.width));
    return Math.floor(ratio * 16);
  }

  function handleClapPointerDown(i: number, e: React.PointerEvent<HTMLButtonElement>) {
    if (busy) return;
    onPreviewPad("Clap");
    if (i === current) {
      dragActiveRef.current = true;
      dragStepRef.current = i;
      onDragPreview(i);
      try {
        e.currentTarget.setPointerCapture(e.pointerId);
      } catch {
        // Synthetic pointer events in tests may not hold a pointer capture
      }
    } else if (i !== 4) {
      // Direct click on any non-Clap1 step moves Clap 2 immediately
      onShift(i);
    }
  }

  function handleClapPointerMove(e: React.PointerEvent<HTMLButtonElement>) {
    if (!dragActiveRef.current || busy) return;
    const next = resolveStepFromClientX(e.clientX, e.clientY);
    if (next !== null && next !== dragStepRef.current) {
      dragStepRef.current = next;
      onDragPreview(next);
    }
  }

  function finishDrag(e: React.PointerEvent<HTMLButtonElement>, cancel = false) {
    if (!dragActiveRef.current) return;
    dragActiveRef.current = false;
    const dropped = cancel
      ? undefined
      : (resolveStepFromClientX(e.clientX, e.clientY) ?? dragStepRef.current);
    dragStepRef.current = undefined;
    onDragPreview(undefined);
    try {
      if (e.currentTarget.hasPointerCapture(e.pointerId)) {
        e.currentTarget.releasePointerCapture(e.pointerId);
      }
    } catch {
      // Ignore synthetic pointer capture release
    }
    if (!cancel && dropped !== undefined && dropped !== current) {
      onShift(dropped);
    }
  }

  return (
    <section
      className="calm-card clpStageCard"
      aria-label="Sân khấu nghe đối chiếu và lưới nhịp 16 bước"
    >
      {/* 1. Concise Instruction & Live Beat Counter */}
      <div className="clpStageTopRow">
        <p className="clpPromptLine">
          <strong>Clap</strong> là tiếng vỗ tay. Nghe và căn tiếng vỗ tay thứ hai
          rơi đúng vào{" "}
          {earCheck ? (
            <span className="clpAccentText">Phách 4 theo tai của bạn</span>
          ) : (
            <span className="clpAccentText">Phách 4 (Ô 13)</span>
          )}
          .
        </p>

        <span
          className={`clpBeatCounter studioMono${liveBeatNumber ? " isLive" : ""}`}
        >
          Phách {liveBeatNumber ?? "—"} / 4
        </span>
      </div>

      {/* 2. Single Unified Audio Reference Bar */}
      <div className="clpTransportRow" role="group" aria-label="Điều khiển nghe đối chiếu">
        <div className="clpTransportBtns">
          <button
            type="button"
            aria-label="Bản của tôi"
            aria-pressed={playing === "Bản của tôi"}
            className={`clpAudioBtn${playing === "Bản của tôi" ? " isPlaying" : ""}`}
            onClick={onPlayMine}
          >
            {playing === "Bản của tôi" ? (
              <span className="clpMiniEq" aria-hidden="true">
                <i />
                <i />
                <i />
              </span>
            ) : (
              <Play aria-hidden="true" />
            )}
            <span>Bản của tôi</span>
            <kbd className="studioMono" aria-hidden="true">
              Space
            </kbd>
          </button>

          <button
            type="button"
            aria-label="Nghe mẫu"
            aria-pressed={playing === "Nghe mẫu"}
            className={`clpAudioBtn${playing === "Nghe mẫu" ? " isPlaying" : ""}`}
            onClick={onPlayTarget}
          >
            {playing === "Nghe mẫu" ? (
              <span className="clpMiniEq" aria-hidden="true">
                <i />
                <i />
                <i />
              </span>
            ) : (
              <Play aria-hidden="true" />
            )}
            <span>Nghe mẫu</span>
            <kbd className="studioMono" aria-hidden="true">
              M
            </kbd>
          </button>

          <button
            type="button"
            aria-label="Lần nộp trước"
            aria-pressed={playing === "Lần trước"}
            disabled={!previousScore}
            className={`clpAudioBtn${playing === "Lần trước" ? " isPlaying" : ""}`}
            onClick={onPlayPrevious}
          >
            {playing === "Lần trước" ? (
              <Square aria-hidden="true" />
            ) : (
              <Play aria-hidden="true" />
            )}
            <span>Lần nộp trước</span>
          </button>
        </div>

        <div className="clpCountToggle">
          <button
            type="button"
            role="switch"
            aria-checked={countBeats}
            aria-label="Đếm phách 1–4"
            className={`clpSwitch${countBeats ? " isOn" : ""}`}
            onClick={onToggleCountBeats}
          >
            <span className="clpSwitchThumb" aria-hidden="true" />
          </button>
          <span className="clpCountLbl" onClick={onToggleCountBeats}>
            Đếm phách 1–4
          </span>
        </div>
      </div>

      {/* 3. 16-Step Grouped Sequencer Surface */}
      <div className="calm-subpanel clpSequencerBox">
        <div className="clpSeqMetaRow">
          <div className="clpSeqTitleGroup">
            <span className="clpSeqEyebrow studioMono">LƯỚI NHỊP 16 BƯỚC</span>
            <span className="clpSeqHint">
              Click trực tiếp lên hàng Clap hoặc dùng phím ← → để dịch Clap 2
            </span>
          </div>
          <span className="clpStepMs studioMono">1 bước = {msPerStep} ms</span>
        </div>

        <div className="clpGridShell">
          {/* Left Track Labels */}
          <div className="clpTrackCol" aria-hidden="true">
            <div className="clpTrackSpacer" />
            <div className="clpTrackTag">
              <strong>Kick</strong>
              <small>Phách 1, 3</small>
            </div>
            <div className="clpTrackTag isClap">
              <strong>Clap</strong>
              <small>Phách 2, 4</small>
            </div>
          </div>

          {/* 4 Distinct Beat Clusters (grid-cols-4 gap-2.5) */}
          <div className="clpBeatClusters" ref={gridRef}>
            {BEAT_GROUPS.map((grp) => {
              const isBeat4Locked =
                grp.role === "clap2" && isLockedBeat4 && !earCheck;
              const isBeat2 = grp.role === "clap1";
              return (
                <div
                  key={grp.id}
                  className={
                    "clpBeatCluster" +
                    (grp.id % 2 === 1 ? " isEvenBeat" : " isOddBeat") +
                    (isBeat4Locked ? " isBeatLocked" : "") +
                    (isBeat2 ? " isBeatClap1" : "")
                  }
                >
                  {/* Beat Cluster Header */}
                  <div className="clpClusterHead">
                    <span className="clpClusterName">{grp.title}</span>
                    <span className="clpClusterRange studioMono">{grp.range}</span>
                  </div>

                  {/* Step Numbers 1..16 */}
                  <div className="clpStepNums">
                    {grp.steps.map((sIdx) => (
                      <span
                        key={sIdx}
                        className={
                          "clpStepNum studioMono" +
                          (playheadStep === sIdx ? " isPlayhead" : "")
                        }
                      >
                        {sIdx + 1}
                      </span>
                    ))}
                  </div>

                  {/* Row 1: Kick Pads (Soft Brushed Platinum — ZERO harsh pure white) */}
                  <div className="clpPadRow">
                    {grp.steps.map((sIdx) => {
                      const hasKick = score.notes.some(
                        (n) => n.track === "Kick" && n.tick === sIdx * stepSize,
                      );
                      const isPlayhead = playheadStep === sIdx;
                      return (
                        <button
                          key={`kick-${sIdx}`}
                          type="button"
                          aria-label={`Kick bước ${sIdx + 1}`}
                          aria-pressed={hasKick}
                          className={
                            "clpPad isKickRow" +
                            (hasKick ? " isKickOn" : "") +
                            (isPlayhead ? " isPlayingStep" : "") +
                            (isPlayhead && hasKick ? " isHitPulse" : "")
                          }
                          onClick={() => onPreviewPad("Kick")}
                        >
                          <span className="clpPadDot" aria-hidden="true" />
                          <span className="clpPadLed" aria-hidden="true" />
                        </button>
                      );
                    })}
                  </div>

                  {/* Row 2: Clap Pads (Interactive, Draggable, Locked Emerald on Step 13) */}
                  <div className="clpPadRow">
                    {grp.steps.map((sIdx) => {
                      const note = score.notes.find(
                        (n, j) =>
                          n.track === "Clap" &&
                          (j === clap2Index && drag !== undefined
                            ? drag * stepSize
                            : n.tick) ===
                            sIdx * stepSize,
                      );
                      const isClap2 = sIdx === activeClapStep;
                      const isClap1 = Boolean(note && !isClap2);
                      const isTargetGuide =
                        !earCheck && sIdx === 12 && activeClapStep !== 12;
                      const isLockedPad =
                        !earCheck && isClap2 && sIdx === 12;
                      const isPlayhead = playheadStep === sIdx;
                      return (
                        <button
                          key={`clap-${sIdx}`}
                          type="button"
                          data-clap-step={sIdx}
                          aria-label={`Clap bước ${sIdx + 1}`}
                          aria-pressed={Boolean(note)}
                          disabled={busy}
                          className={
                            "clpPad isClapRow" +
                            (note ? " Clap" : "") +
                            (isClap1 ? " isClap1On" : "") +
                            (isClap2 && !isLockedPad ? " isClap2On" : "") +
                            (isLockedPad ? " isClapLocked" : "") +
                            (isTargetGuide ? " isTargetGuide" : "") +
                            (isPlayhead ? " isPlayingStep" : "") +
                            (isPlayhead && note ? " isHitPulse" : "")
                          }
                          style={
                            isClap2
                              ? { touchAction: "none", cursor: "grab" }
                              : undefined
                          }
                          onPointerDown={(e) => handleClapPointerDown(sIdx, e)}
                          onPointerMove={handleClapPointerMove}
                          onPointerUp={(e) => finishDrag(e, false)}
                          onPointerCancel={(e) => finishDrag(e, true)}
                        >
                          <span className="clpPadDot" aria-hidden="true" />
                          <span className="clpPadLed" aria-hidden="true" />
                        </button>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* 4. Timing Offset / Status Feedback Banner (220ms smooth color shift) */}
      <div
        className={
          "clpStatusStrip" +
          (earCheck
            ? " isEarMode"
            : isLockedBeat4
              ? " isLocked"
              : " isWarn")
        }
      >
        <div className="clpStatusLeft">
          <span className="clpStatusBadge studioMono">
            {earCheck
              ? "TỰ KIỂM BẰNG TAI"
              : isLockedBeat4
                ? "CHUẨN PHÁCH 4"
                : offsetSteps > 0
                  ? "TRỄ PHÁCH 4"
                  : "SỚM PHÁCH 4"}
          </span>
          <strong className="clpStatusHeadline">
            {earCheck
              ? "Đã ẩn gợi ý thị giác — nghe bản của bạn và đếm 1–2–3–4."
              : isLockedBeat4
                ? "Độ lệch 0 ms · Khớp phách 4 (Ô 13)"
                : `Lệch ${offsetMs > 0 ? "+" : ""}${offsetMs} ms so với phách 4 (Ô 13)`}
          </strong>
        </div>

        <span className="clpStatusRight">
          {earCheck
            ? "Dùng phím ← → dịch Clap 2 rồi bấm nút chấm nhịp."
            : isLockedBeat4
              ? "Nghe lại Bản của tôi để cảm nhận tiếng vỗ tay khóa chặt vào nhịp."
              : offsetSteps > 0
                ? "Clap 2 vào sau phách 4 — bấm ← để kéo về Ô 13."
                : "Clap 2 vào sớm trước phách 4 — bấm → để đẩy tới Ô 13."}
        </span>
      </div>

      {/* Inline API Save/Conflict/Error Recovery Strip (zero clutter when idle) */}
      {(deviceError || status) && (
        <div className="clpSyncBar">
          <small className="clpSyncMsg studioMono" role="status">
            {deviceError || status}
          </small>
          {status === "Chưa lưu" && (
            <button
              type="button"
              className="clpMiniActionBtn"
              onClick={onRetrySave}
            >
              Thử lại
            </button>
          )}
          {status === "Xung đột bản nháp" && (
            <button
              type="button"
              className="clpMiniActionBtn"
              onClick={onReloadPage}
            >
              Bỏ thay đổi ở tab này và tải bản đã lưu
            </button>
          )}
        </div>
      )}

      {/* 5. Footer Controls Row */}
      <div className="clpFooterRow">
        <div className="clpFooterLeft">
          <div className="clpStepNavGroup">
            <button
              type="button"
              className="clpNudgeBtn"
              aria-label="Sang trái"
              disabled={busy || current <= 0}
              onClick={() => onShift(current - 1)}
            >
              <ChevronLeft aria-hidden="true" />
            </button>

            <div className="clpPosReadout">
              <small>Clap 2 đang ở</small>
              <strong className="studioMono">
                Bước {activeClapStep + 1}
                {!earCheck && (
                  <> · {offsetMs > 0 ? `+${offsetMs}` : offsetMs} ms</>
                )}
              </strong>
            </div>

            <button
              type="button"
              className="clpNudgeBtn"
              aria-label="Sang phải"
              disabled={busy || current >= 15}
              onClick={() => onShift(current + 1)}
            >
              <ChevronRight aria-hidden="true" />
            </button>
          </div>

          <button
            type="button"
            className="clpQuietBtn"
            disabled={busy || !canUndo}
            onClick={onUndo}
          >
            Hoàn tác
          </button>

          {canRedo ? (
            <button
              type="button"
              className="clpQuietBtn"
              disabled={busy}
              onClick={onRedo}
            >
              Làm lại
            </button>
          ) : (
            <button
              type="button"
              className="clpQuietBtn"
              disabled={busy}
              onClick={onResetDraft}
            >
              Làm lại bài
            </button>
          )}
        </div>

        <button
          type="button"
          className="clpSubmitBtn"
          disabled={!canSubmit}
          onClick={onSubmit}
        >
          Kiểm tra bài
        </button>
      </div>
    </section>
  );
}
