import { useEffect, useRef, useState } from "react";
import {
  ChevronDown,
  Pause,
  Play,
  Repeat,
  SkipBack,
  Square,
  Timer,
} from "lucide-react";
import type { Project } from "./models";
import type { lanes } from "./song";
import { STUDIO_TASKS, type StudioViewMode } from "./studioTypes";
import { StudioExportPopover } from "./StudioExportPopover";

interface StudioTransportBarProps {
  viewMode: StudioViewMode;
  onChangeView: (next: StudioViewMode) => void;
  playing: boolean;
  referenceOn: boolean;
  mode: Project["mode"];
  position: number;
  bpm: number;
  defaultBpm: number;
  loopOn: boolean;
  metronomeOn: boolean;
  taskKey: string;
  taskShort: string;
  style: string;
  canCheck: boolean;
  busy: boolean;
  exportRate: 44100 | 48000;
  hasNotes: boolean;
  activeLaneSet: Set<string>;
  onRewind: () => void;
  onStop: () => void;
  onTogglePlay: () => void;
  onToggleLoop: () => void;
  onToggleMetronome: () => void;
  onToggleReference: () => void;
  onChangeBpm: (next: number) => void;
  onSelectTask: (key: string, nextStyle: string) => void;
  onChangeRate: (rate: 44100 | 48000) => void;
  onExportWav: () => void;
  onExportMidi: () => void;
  onExportJson: () => void;
  onExportStem: (lane: (typeof lanes)[number]) => void;
  onImportFile: (file: File) => void;
  onResetTask: () => void;
  onCheckMission: () => void;
}

function formatBarBeatTick(position: number, mode: Project["mode"]): string {
  const totalBars = mode === "SONG" ? 4 : 1;
  const clamped = Math.max(0, Math.min(0.9999, position));
  const totalBeats = clamped * totalBars * 4;
  const bar = Math.floor(totalBeats / 4) + 1;
  const beat = Math.floor(totalBeats % 4) + 1;
  const tick = Math.floor((totalBeats - Math.floor(totalBeats)) * 96);
  return `${String(bar).padStart(3, "0")}.${String(beat).padStart(2, "0")}.${String(tick).padStart(2, "0")}`;
}

export function StudioTransportBar({
  viewMode,
  onChangeView,
  playing,
  referenceOn,
  mode,
  position,
  bpm,
  defaultBpm,
  loopOn,
  metronomeOn,
  taskKey,
  taskShort,
  style,
  canCheck,
  busy,
  exportRate,
  hasNotes,
  activeLaneSet,
  onRewind,
  onStop,
  onTogglePlay,
  onToggleLoop,
  onToggleMetronome,
  onToggleReference,
  onChangeBpm,
  onSelectTask,
  onChangeRate,
  onExportWav,
  onExportMidi,
  onExportJson,
  onExportStem,
  onImportFile,
  onResetTask,
  onCheckMission,
}: StudioTransportBarProps) {
  const [missionOpen, setMissionOpen] = useState(false);
  const [draggingBpm, setDraggingBpm] = useState(false);
  const missionRef = useRef<HTMLDivElement>(null);
  const bpmBtnRef = useRef<HTMLButtonElement>(null);
  const dragStartY = useRef(0);
  const dragStartBpm = useRef(bpm);
  const lastBpmSent = useRef(bpm);
  const bpmLatestRef = useRef({ bpm, onChangeBpm });
  bpmLatestRef.current = { bpm, onChangeBpm };

  useEffect(() => {
    const el = bpmBtnRef.current;
    if (!el) return;
    const handleWheel = (e: WheelEvent) => {
      e.preventDefault();
      const { bpm: cur, onChangeBpm: emit } = bpmLatestRef.current;
      const step = e.shiftKey ? 1 : 2;
      const dir = e.deltaY < 0 ? 1 : -1;
      const next = Math.max(60, Math.min(180, Math.round(cur + dir * step)));
      if (next !== cur) emit(next);
    };
    el.addEventListener("wheel", handleWheel, { passive: false });
    return () => el.removeEventListener("wheel", handleWheel);
  }, []);

  useEffect(() => {
    if (!missionOpen) return;
    const onDown = (e: MouseEvent) => {
      if (!missionRef.current?.contains(e.target as Node))
        setMissionOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMissionOpen(false);
    };
    window.addEventListener("mousedown", onDown);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [missionOpen]);

  function startBpmDrag(e: React.PointerEvent<HTMLButtonElement>) {
    e.preventDefault();
    if (e.altKey) {
      onChangeBpm(defaultBpm);
      return;
    }
    setDraggingBpm(true);
    dragStartY.current = e.clientY;
    dragStartBpm.current = bpm;
    lastBpmSent.current = bpm;

    const prevCursor = document.body.style.cursor;
    const prevSelect = document.body.style.userSelect;
    document.body.style.cursor = "ns-resize";
    document.body.style.userSelect = "none";

    const onMove = (ev: PointerEvent) => {
      const dy = dragStartY.current - ev.clientY;
      const mult = ev.shiftKey ? 0.1 : 0.45;
      const raw = dragStartBpm.current + dy * mult;
      const next = Math.max(60, Math.min(180, Math.round(raw)));
      if (next !== lastBpmSent.current) {
        lastBpmSent.current = next;
        onChangeBpm(next);
      }
    };
    const onUp = () => {
      setDraggingBpm(false);
      document.body.style.cursor = prevCursor;
      document.body.style.userSelect = prevSelect;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }

  return (
    <header className="stTransportBar" aria-label="Thanh điều khiển phòng thu">
      {/* Left: Title + Sliding Segmented Hub/DAW */}
      <div className="stTransportLeft">
        <strong className="stBrandTitle">Studio Hub · DAW</strong>
        <div
          className="stModeSegment"
          role="tablist"
          aria-label="Chế độ Studio"
          data-active={viewMode}
        >
          <span className="stSegmentSlider" aria-hidden="true" />
          <button
            type="button"
            role="tab"
            aria-selected={viewMode === "hub"}
            className={viewMode === "hub" ? "isActive" : ""}
            onClick={() => onChangeView("hub")}
          >
            Tổng quan Hub
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={viewMode === "daw"}
            className={viewMode === "daw" ? "isActive" : ""}
            onClick={() => onChangeView("daw")}
          >
            Bàn DAW
          </button>
        </div>
      </div>

      {/* Center: Hardware Transport + Recessed OLED + Metronome + Mẫu A/B */}
      <div className="stTransportCenter">
        <div className="stHwBtnGroup" role="group" aria-label="Phát nhạc">
          <button
            type="button"
            className="stHwIconBtn"
            title="Về đầu ô nhịp 1 [Home]"
            aria-label="Về đầu ô nhịp 1"
            onClick={onRewind}
          >
            <SkipBack />
          </button>
          <button
            type="button"
            className="stHwIconBtn"
            title="Dừng âm & về đầu [Esc]"
            aria-label="Dừng âm"
            onClick={onStop}
          >
            <Square />
          </button>
          <button
            type="button"
            className={`stHwPlayBtn${playing ? " isPlaying" : ""}`}
            aria-label={(playing ? "Dừng " : "Phát ") + mode}
            title={(playing ? "Tạm dừng " : "Phát ") + mode + " [Space]"}
            onClick={onTogglePlay}
          >
            {playing ? <Pause /> : <Play />}
          </button>
          <button
            type="button"
            className={`stHwIconBtn${loopOn ? " isLit" : ""}`}
            aria-pressed={loopOn}
            title="Lặp 4 ô nhịp [L]"
            aria-label="Lặp đoạn"
            onClick={onToggleLoop}
          >
            <Repeat />
          </button>
        </div>

        <div className="stOledDisplay" aria-label="Thông số đồng hồ DAW">
          <div className="stOledCell">
            <span className="stOledLbl">BAR · BEAT · TICK</span>
            <strong className="stOledVal studioMono" data-testid="studio-oled-clock">
              {formatBarBeatTick(position, mode)}
            </strong>
          </div>
          <i className="stOledDiv" aria-hidden="true" />
          <button
            ref={bpmBtnRef}
            type="button"
            className={`stOledCell stOledBpmBtn${draggingBpm ? " isDragging" : ""}`}
            aria-label="Tempo BPM"
            title={`Kéo dọc hoặc cuộn chuột để đổi BPM · Nháy đúp / Alt+Click về ${defaultBpm} BPM`}
            onPointerDown={startBpmDrag}
            onDoubleClick={() => onChangeBpm(defaultBpm)}
          >
            <span className="stOledLbl">TEMPO</span>
            <strong className="stOledVal studioMono" data-testid="studio-oled-bpm">
              {bpm.toFixed(1)} <small>BPM</small>
            </strong>
          </button>
          <i className="stOledDiv" aria-hidden="true" />
          <div className="stOledCell">
            <span className="stOledLbl">KEY · SIG</span>
            <strong className="stOledVal studioMono">
              C Min <small>4/4</small>
            </strong>
          </div>
          <i className="stOledDiv" aria-hidden="true" />
          <div className="stOledCell stOledDspCell">
            <span className="stOledLbl studioMono">
              48kHz · 24b <em className="stDspPct">{playing ? "9%" : "4%"}</em>
            </span>
            <span className="stDspMiniBar" aria-hidden="true">
              <i style={{ width: playing ? "36%" : "14%" }} />
            </span>
          </div>
        </div>

        <button
          type="button"
          className={`stHwIconBtn stMetroBtn${metronomeOn ? " isLit" : ""}`}
          aria-pressed={metronomeOn}
          title="Nhịp đếm Metronome (phách 1 cao hơn phách 2–4)"
          aria-label="Metronome"
          onClick={onToggleMetronome}
        >
          <Timer />
        </button>

        <button
          type="button"
          className={`stHwBtn stRefAbBtn${referenceOn ? " isRefActive" : ""}`}
          aria-label="Nghe mẫu"
          aria-pressed={referenceOn}
          title="Chuyển tức thì không ngắt nhạc giữa bản của bạn và Mẫu chuẩn [M]"
          onClick={onToggleReference}
        >
          <i className="stRefLed" aria-hidden="true" />
          <span>Mẫu A/B</span>
        </button>
      </div>

      {/* Right: Mission Pill + Export/Import Popover + Primary Champagne CTA */}
      <div className="stTransportRight">
        <div className="stMissionPickerWrap" ref={missionRef}>
          <button
            type="button"
            className="stMissionPill"
            aria-expanded={missionOpen}
            title="Chọn nhiệm vụ thực hành & phong cách"
            onClick={() => setMissionOpen((v) => !v)}
          >
            <span className="stStyleBadge studioMono">{style}</span>
            <span className="stMissionPillText">{taskShort}</span>
            <ChevronDown className="stCaretIcon" />
          </button>

          {missionOpen && (
            <div
              className="stMissionPopover"
              role="dialog"
              aria-label="Chọn nhiệm vụ và phong cách"
            >
              <div className="stMissionPopStyleRow">
                <span>Phong cách</span>
                <div className="stStylePills">
                  {(["R&B", "Trap"] as const).map((s) => (
                    <button
                      key={s}
                      type="button"
                      className={style === s ? "isActive" : ""}
                      onClick={() => {
                        onSelectTask(taskKey, s);
                        setMissionOpen(false);
                      }}
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
              <div className="stMissionPopList">
                {STUDIO_TASKS.map(([k, title]) => (
                  <button
                    key={k}
                    type="button"
                    className={`stMissionPopItem${k === taskKey ? " isCurrent" : ""}`}
                    onClick={() => {
                      onSelectTask(k, style);
                      setMissionOpen(false);
                    }}
                  >
                    <span>{title}</span>
                    {k === taskKey && <i className="stCurrentDot" />}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        <StudioExportPopover
          mode={mode}
          exportRate={exportRate}
          hasNotes={hasNotes}
          activeLaneSet={activeLaneSet}
          onChangeRate={onChangeRate}
          onExportWav={onExportWav}
          onExportMidi={onExportMidi}
          onExportJson={onExportJson}
          onExportStem={onExportStem}
          onImportFile={onImportFile}
          onResetTask={onResetTask}
        />

        <button
          type="button"
          className="stPrimaryCta"
          disabled={busy || !canCheck}
          onClick={onCheckMission}
        >
          Kiểm tra nhiệm vụ
        </button>
      </div>
    </header>
  );
}
