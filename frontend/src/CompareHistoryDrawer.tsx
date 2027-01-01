import { useEffect, useRef } from "react";
import { Download, Upload, X } from "lucide-react";
import type { Log } from "./models";
import { saveBlob } from "./song";

interface CompareHistoryDrawerProps {
  open: boolean;
  onClose: () => void;
  logs: Log[];
  onImportCsv: (file: File) => void;
}

export function CompareHistoryDrawer({
  open,
  onClose,
  logs,
  onImportCsv,
}: CompareHistoryDrawerProps) {
  const csvInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const totalRounds = logs.length * 8;
  const totalCorrect = logs.reduce((sum, item) => sum + item.score, 0);
  const accuracyPct =
    totalRounds > 0 ? Math.round((totalCorrect / totalRounds) * 100) : null;

  return (
    <div
      className={`cmpDrawerLayer${open ? " isOpen" : ""}`}
      aria-hidden={!open}
    >
      <div className="cmpDrawerBackdrop" onClick={onClose} />

      <aside
        className="cmpDrawerPanel"
        role="dialog"
        aria-label="Phiên đã lưu và CSV ABX"
      >
        <div className="cmpDrawerHead">
          <div>
            <h2>Phiên đã lưu &amp; CSV ABX</h2>
            <p className="cmpDrawerSub">
              Lịch sử kiểm tra mù cục bộ trên trình duyệt
            </p>
          </div>
          <button
            type="button"
            className="cmpDrawerClose"
            aria-label="Đóng lịch sử"
            tabIndex={open ? 0 : -1}
            onClick={onClose}
          >
            <X />
          </button>
        </div>

        {/* Cumulative accuracy card */}
        <div className="calm-subpanel cmpDrawerSummary">
          <div>
            <span className="cmpSumEyebrow studioMono">ĐỘ CHUẨN TÍCH LŨY</span>
            <strong className="cmpSumValue studioMono">
              {accuracyPct !== null ? `${accuracyPct}%` : "—"}
            </strong>
          </div>
          <div className="cmpSumMeta studioMono">
            <span>{logs.length} phiên</span>
            <span>
              {totalRounds > 0 ? `${totalCorrect}/${totalRounds} lượt đúng` : "Chưa có lượt"}
            </span>
          </div>
        </div>

        {/* Saved Sessions List */}
        <div className="cmpDrawerBody">
          {logs.length === 0 ? (
            <div className="calm-subpanel cmpDrawerEmpty">
              <strong>Chưa có phiên kiểm tra mù nào</strong>
              <p>
                Hoàn thành 8 lượt trong chế độ Kiểm tra mù ABX hoặc nhập tệp CSV
                từ máy để lưu lại lịch sử.
              </p>
            </div>
          ) : (
            <ul className="cmpLogList">
              {logs.map((entry) => (
                <li key={entry.token} className="calm-subpanel cmpLogItem">
                  <div className="cmpLogInfo">
                    <strong className="studioMono">
                      {entry.score}/8 lượt đúng
                    </strong>
                    <small className="studioMono">
                      {entry.saved.slice(0, 10)} · {entry.origin}
                    </small>
                  </div>
                  <button
                    type="button"
                    className="cmpQuietBtn cmpExportBtn"
                    onClick={() =>
                      saveBlob(
                        new Blob([entry.csv], { type: "text/csv" }),
                        "abx.csv",
                      )
                    }
                  >
                    <Download aria-hidden="true" />
                    <span>Xuất CSV</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        {/* Footer: Custom Dashed CSV Import (replaces browser Choose File) */}
        <div className="cmpDrawerFoot">
          <input
            ref={csvInputRef}
            className="cmpSrFile"
            type="file"
            accept=".csv"
            aria-label="Nhập CSV ABX"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onImportCsv(f);
              e.target.value = "";
            }}
          />
          <button
            type="button"
            className="cmpCsvDropBtn"
            tabIndex={open ? 0 : -1}
            onClick={() => csvInputRef.current?.click()}
          >
            <Upload aria-hidden="true" />
            <span>Chọn tệp CSV từ máy</span>
          </button>
        </div>
      </aside>
    </div>
  );
}
