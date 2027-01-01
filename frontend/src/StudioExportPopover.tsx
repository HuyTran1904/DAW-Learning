import { useEffect, useRef, useState } from "react";
import {
  ChevronDown,
  Download,
  FileAudio,
  FileCode2,
  FileMusic,
  FolderUp,
  RotateCcw,
} from "lucide-react";
import { lanes } from "./song";
import type { Project } from "./models";

interface StudioExportPopoverProps {
  mode: Project["mode"];
  exportRate: 44100 | 48000;
  hasNotes: boolean;
  activeLaneSet: Set<string>;
  onChangeRate: (rate: 44100 | 48000) => void;
  onExportWav: () => void;
  onExportMidi: () => void;
  onExportJson: () => void;
  onExportStem: (lane: (typeof lanes)[number]) => void;
  onImportFile: (file: File) => void;
  onResetTask: () => void;
}

export function StudioExportPopover({
  mode,
  exportRate,
  hasNotes,
  activeLaneSet,
  onChangeRate,
  onExportWav,
  onExportMidi,
  onExportJson,
  onExportStem,
  onImportFile,
  onResetTask,
}: StudioExportPopoverProps) {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      if (!wrapRef.current?.contains(e.target as Node)) setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("mousedown", onDown);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("mousedown", onDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <div className="stExportWrap" ref={wrapRef}>
      <button
        type="button"
        className={`stHwBtn stExportTrigger${open ? " isOpen" : ""}`}
        aria-expanded={open}
        aria-haspopup="dialog"
        onClick={() => setOpen((v) => !v)}
      >
        <span>Xuất / Nhập</span>
        <ChevronDown className="stCaretIcon" />
      </button>

      {open && (
        <div
          className="stExportPopover"
          role="dialog"
          aria-label="Xuất và nhập tệp dự án"
        >
          <div className="stPopSection">
            <div className="stPopHeadRow">
              <span className="stPopTitle">XUẤT ÂM THANH &amp; MIDI</span>
              <label className="stPopRateSelect">
                <span className="sr-only">WAV · PCM 24 bit</span>
                <select
                  aria-label="WAV · PCM 24 bit"
                  value={exportRate}
                  onChange={(e) =>
                    onChangeRate(e.target.value === "44100" ? 44100 : 48000)
                  }
                >
                  <option value={48000}>24-bit · 48 kHz</option>
                  <option value={44100}>24-bit · 44,1 kHz</option>
                </select>
              </label>
            </div>

            <div className="stPopActionGrid">
              <button
                type="button"
                className="stPopItemBtn"
                disabled={!hasNotes}
                onClick={() => {
                  onExportWav();
                  setOpen(false);
                }}
              >
                <FileAudio />
                <div>
                  <strong>Xuất WAV</strong>
                  <small className="studioMono">
                    PCM 24-bit · {exportRate === 48000 ? "48" : "44.1"} kHz
                  </small>
                </div>
              </button>

              <button
                type="button"
                className="stPopItemBtn"
                disabled={!hasNotes}
                onClick={() => {
                  onExportMidi();
                  setOpen(false);
                }}
              >
                <FileMusic />
                <div>
                  <strong>Xuất MIDI {mode}</strong>
                  <small className="studioMono">4/4 · 2400 PPQ</small>
                </div>
              </button>

              <button
                type="button"
                className="stPopItemBtn"
                onClick={() => {
                  onExportJson();
                  setOpen(false);
                }}
              >
                <FileCode2 />
                <div>
                  <strong>Xuất dự án JSON</strong>
                  <small>Giữ đủ pattern &amp; bộ trộn</small>
                </div>
              </button>
            </div>
          </div>

          <div className="stPopSection">
            <span className="stPopTitle">TẢI TỪNG BÈ CÙNG MỐC ({mode})</span>
            <div className="stPopStemsRow">
              {lanes.map((lane) => (
                <button
                  key={lane}
                  type="button"
                  className="stPopStemChip"
                  disabled={!activeLaneSet.has(lane)}
                  onClick={() => onExportStem(lane)}
                >
                  <Download />
                  <span>{lane}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="stPopSection stPopFooter">
            <button
              type="button"
              className="stPopImportBtn"
              onClick={() => fileInputRef.current?.click()}
            >
              <FolderUp />
              <span>Nạp tệp dự án (.json / .mid)</span>
            </button>
            <input
              ref={fileInputRef}
              type="file"
              className="sr-only"
              aria-label="Mở lại dự án hoặc MIDI"
              accept=".json,.mid,.midi"
              onChange={(e) => {
                const f = e.target.files?.[0];
                e.target.value = "";
                if (f) {
                  onImportFile(f);
                  setOpen(false);
                }
              }}
            />

            <button
              type="button"
              className="stPopResetBtn"
              onClick={() => {
                onResetTask();
                setOpen(false);
              }}
            >
              <RotateCcw />
              <span>Làm lại nhiệm vụ</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
