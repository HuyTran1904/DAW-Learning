import { Link } from "react-router-dom";
import { ArrowUpRight, Clock } from "lucide-react";
import type { Prefs } from "./CoachMemory";
import type { Version } from "./models";
import { StudioReview } from "./StudioReview";

interface MixHistoryTabProps {
  scope: number;
  genre: string;
  stop?: () => void;
  versions: Version[];
  prefs: Prefs;
  onUpdatePrefs: (next: Prefs | ((p: Prefs) => Prefs)) => void;
  onGoToCoach: () => void;
}

function metricStr(v: Version, keys: string[], unit: string): string {
  const m = v.metrics.find((item) =>
    keys.some((k) => item.name.toLowerCase().includes(k)),
  );
  if (!m || m.value == null || !Number.isFinite(m.value)) return "—";
  return `${m.value.toFixed(1)} ${unit}`;
}

export function MixHistoryTab({
  scope,
  genre,
  stop,
  versions,
  prefs,
  onUpdatePrefs,
  onGoToCoach,
}: MixHistoryTabProps) {
  return (
    <div className="mxHistoryTab">
      <div className="mxHistHeadRow">
        <span className="mxSettingsEyebrow studioMono">
          PHIÊN BẢN ĐÃ LƯU SỐ ĐO ({versions.length})
        </span>
        <Link className="mxHistAllLink" to="/studio/history">
          So sánh A/B →
        </Link>
      </div>

      {versions.length === 0 ? (
        <div className="calm-subpanel mxHistEmpty">
          <Clock aria-hidden="true" />
          <strong>Chưa có phiên bản âm thanh nào được lưu</strong>
          <p>
            Nạp tệp WAV/MP3 và bấm Đo âm thanh, sau đó lưu phiên bản để theo dõi
            tiến độ LUFS &amp; Peak qua từng lần mix.
          </p>
          <button
            type="button"
            className="mxBtnQuiet"
            onClick={onGoToCoach}
          >
            Quay lại AI MixCoach
          </button>
        </div>
      ) : (
        <ul className="mxHistList">
          {versions.map((v) => (
            <li key={v.id} className="calm-subpanel mxHistItem">
              <div className="mxHistItemTop">
                <div className="mxHistTitleCol">
                  <strong>{v.project}</strong>
                  <small className="studioMono">
                    {v.version} · {v.saved.slice(0, 10)}
                  </small>
                </div>
                <Link
                  className="mxHistOpenBtn"
                  to={`/studio/history?b=${v.id}`}
                  title="Mở so sánh chi tiết"
                >
                  <span>Mở</span>
                  <ArrowUpRight aria-hidden="true" />
                </Link>
              </div>
              <div className="mxHistMetrics studioMono">
                <span>LUFS: {metricStr(v, ["lufs", "integrated"], "LUFS")}</span>
                <span>Peak: {metricStr(v, ["peak", "dbtp"], "dB")}</span>
              </div>
            </li>
          ))}
        </ul>
      )}

      <div className="mxHistSubWrap">
        <StudioReview
          key={"review-" + scope}
          genre={genre || prefs.genre}
          stop={stop}
          history={prefs.submissions}
          add={(row) =>
            onUpdatePrefs((p) => ({
              ...p,
              submissions: [row, ...p.submissions],
            }))
          }
        />
      </div>
    </div>
  );
}
