import { Link } from "react-router-dom";
import {
  Activity,
  AudioLines,
  Drum,
  Layers,
  Piano as PianoIcon,
  SlidersHorizontal,
} from "lucide-react";
import type { Version } from "./models";
import type { StudioDockTab } from "./studioTypes";

interface StudioHubViewProps {
  taskTitle: string;
  style: string;
  bpm: number;
  versions: Version[];
  onOpenDaw: (tab: StudioDockTab) => void;
}

function extractLufs(v: Version): string {
  const m = v.metrics.find(
    (item) =>
      item.name.toLowerCase().includes("lufs") ||
      item.name.toLowerCase().includes("integrated"),
  );
  if (!m || m.value == null || !Number.isFinite(m.value)) return "—";
  return `${m.value.toFixed(1)} LUFS`;
}

export function StudioHubView({
  taskTitle,
  style,
  bpm,
  versions,
  onOpenDaw,
}: StudioHubViewProps) {
  return (
    <div className="stHubViewport">
      <div className="stHubInner">
        <div className="stHubHead">
          <div>
            <span className="stHubEyebrow studioMono">
              STUDIO WORKSTATION · DSP CỤC BỘ
            </span>
            <h1>Phòng thu thực hành</h1>
            <p>
              Chọn công cụ đo phổ, trộn SSL Console, soạn Piano Roll hoặc mở
              nhanh bản nháp DAW ngay trên trình duyệt.
            </p>
          </div>
          <div className="stHubHeadActions">
            <Link className="stHwBtn" to="/studio/analyze">
              Mở Audio Analyzer →
            </Link>
            <button
              type="button"
              className="stPrimaryCta"
              onClick={() => onOpenDaw("rack")}
            >
              Mở Bàn DAW →
            </button>
          </div>
        </div>

        {/* 3x2 Studio Tools Grid */}
        <section className="stHubToolsGrid" aria-label="Công cụ phòng thu">
          <Link className="stHubToolCard isFeatured" to="/studio/analyze">
            <div className="stHubCardTop">
              <span className="stHubCardIcon">
                <AudioLines />
              </span>
              <span className="stHubCardTag studioMono">WELCH FFT · AI</span>
            </div>
            <strong>AI Coach · Phân tích bài của tôi</strong>
            <p>
              Đo phổ logarit, LUFS, True Peak và hỏi AI MixCoach từng bước chỉnh
              trong FL Studio.
            </p>
            <span className="stHubCardArrow">Mở công cụ →</span>
          </Link>

          <button
            type="button"
            className="stHubToolCard"
            onClick={() => onOpenDaw("rack")}
          >
            <div className="stHubCardTop">
              <span className="stHubCardIcon">
                <Layers />
              </span>
              <span className="stHubCardTag studioMono">FL PLAYLIST · 16-STEP</span>
            </div>
            <strong>Channel Rack &amp; FL Playlist</strong>
            <p>
              Bấm phím Silicone 16 bước và sắp xếp Pattern Clip trên 5 làn track
              trực quan.
            </p>
            <span className="stHubCardArrow">Vào Bàn DAW →</span>
          </button>

          <button
            type="button"
            className="stHubToolCard"
            onClick={() => onOpenDaw("mixer")}
          >
            <div className="stHubCardTop">
              <span className="stHubCardIcon">
                <SlidersHorizontal />
              </span>
              <span className="stHubCardTag studioMono">SSL CONSOLE · 6 CH</span>
            </div>
            <strong>SSL Console Mixer</strong>
            <p>
              Cân bằng fader, núm EQ/Pan, Mute/Solo và theo dõi đồng hồ LED
              Peak-Hold 24 vạch.
            </p>
            <span className="stHubCardArrow">Mở bàn trộn →</span>
          </button>

          <button
            type="button"
            className="stHubToolCard"
            onClick={() => onOpenDaw("roll")}
          >
            <div className="stHubCardTop">
              <span className="stHubCardIcon">
                <PianoIcon />
              </span>
              <span className="stHubCardTag studioMono">MIDI · 2400 PPQ</span>
            </div>
            <strong>Piano Roll MIDI</strong>
            <p>
              Soạn nốt Bass 808, chỉnh độ dài tick chính xác và kéo làn Velocity
              trực tiếp.
            </p>
            <span className="stHubCardArrow">Mở Piano Roll →</span>
          </button>

          <button
            type="button"
            className="stHubToolCard"
            onClick={() => onOpenDaw("proq")}
          >
            <div className="stHubCardTop">
              <span className="stHubCardIcon">
                <Activity />
              </span>
              <span className="stHubCardTag studioMono">PRO-Q · G-BUS COMP</span>
            </div>
            <strong>Pro-Q Spectrum &amp; FX Rack</strong>
            <p>
              Kéo thả 4 nút EQ trực tiếp trên phổ FFT thời gian thực kèm Tape,
              Comp và Plate Reverb.
            </p>
            <span className="stHubCardArrow">Mở FX Rack →</span>
          </button>

          <div className="stHubToolCard isLinksCard">
            <div className="stHubCardTop">
              <span className="stHubCardIcon">
                <Drum />
              </span>
              <span className="stHubCardTag studioMono">ABX · STEM · FL</span>
            </div>
            <strong>Công cụ bổ trợ &amp; Đối chiếu</strong>
            <div className="stHubMiniLinks">
              <Link to="/studio/compare">So sánh A/B · Đối chiếu ABX</Link>
              <Link to="/studio/fl">Sơ đồ FL Studio &amp; bài nghe</Link>
              <Link to="/studio/sound">Phòng nghe nhạc cụ</Link>
              <Link to="/studio/stems">Phân tích stem</Link>
            </div>
          </div>
        </section>

        {/* Playlist-Style Recent Drafts & Saved Versions Table */}
        <section
          className="stHubTableCard"
          aria-label="Dự án và bản nháp gần đây"
        >
          <div className="stHubTableHead">
            <div>
              <h2>Dự án &amp; bản nháp gần đây</h2>
              <small>
                Bản nháp DAW đang làm việc và các phiên bản đã lưu số đo trên
                máy.
              </small>
            </div>
            <Link className="stHubGhostLink" to="/studio/history">
              Lịch sử dự án →
            </Link>
          </div>

          <div className="stHubTableScroll">
            <table className="stHubTable">
              <thead>
                <tr>
                  <th>Tên bản / Dự án</th>
                  <th>Thông số / Phiên bản</th>
                  <th>Ngày lưu</th>
                  <th>LUFS gần nhất</th>
                  <th className="colRight">Mở</th>
                </tr>
              </thead>
              <tbody>
                <tr className="isLiveRow">
                  <td>
                    <span className="stLiveDot" aria-hidden="true" />
                    <strong>{taskTitle}</strong>
                  </td>
                  <td className="studioMono">
                    Nháp DAW · {style} · {bpm} BPM
                  </td>
                  <td className="studioMono">Đang mở</td>
                  <td className="studioMono">—</td>
                  <td className="colRight">
                    <button
                      type="button"
                      className="stRowOpenBtn"
                      onClick={() => onOpenDaw("rack")}
                    >
                      Mở →
                    </button>
                  </td>
                </tr>
                {versions.map((v) => (
                  <tr key={v.id}>
                    <td>
                      <strong>{v.project}</strong>
                    </td>
                    <td className="studioMono">{v.version}</td>
                    <td className="studioMono">{v.saved.slice(0, 10)}</td>
                    <td className="studioMono">{extractLufs(v)}</td>
                    <td className="colRight">
                      <Link
                        className="stRowOpenLink"
                        to={"/studio/history?b=" + v.id}
                      >
                        Mở →
                      </Link>
                    </td>
                  </tr>
                ))}
                {versions.length === 0 && (
                  <tr className="stEmptyRow">
                    <td colSpan={5}>
                      Chưa có tệp âm thanh nào lưu số đo.{" "}
                      <Link to="/studio/analyze">Đo bản mix đầu tiên →</Link>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
