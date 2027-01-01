import { useEffect, useRef } from "react";
import { Ban, Copy, Eraser, Pencil, Scissors } from "lucide-react";
import type { Project } from "./models";
import { lanes } from "./song";
import {
  RHODES_BAR_CHORDS,
  TRACK_META,
  type PlaylistTool,
  type StudioMeterSnapshot,
  type StudioTrackId,
} from "./studioTypes";

interface StudioFlPlaylistProps {
  project: Project;
  selectedTrack: StudioTrackId;
  tool: PlaylistTool;
  mutedClipKeys: Set<string>;
  rhodesMuted: boolean;
  rhodesSolo: boolean;
  rhodesMutedBars: Set<number>;
  meterRef: React.MutableRefObject<StudioMeterSnapshot>;
  onSelectTool: (tool: PlaylistTool) => void;
  onSelectTrack: (track: StudioTrackId) => void;
  onAuditionTrack: (trackIndex: number) => void;
  onSelectPattern: (index: number) => void;
  onAddPattern: (kind: "new" | "copy" | "split") => void;
  onPlaceClip: (bar: number) => void;
  onSetCellMute: (cellKey: string, muted: boolean) => void;
  onToggleCellMute: (cellKey: string) => void;
  onToggleLaneMute: (laneIndex: number) => void;
  onToggleLaneSolo: (laneIndex: number) => void;
  onToggleRhodesMute: () => void;
  onToggleRhodesSolo: () => void;
  onToggleRhodesBar: (bar: number) => void;
  onSeek: (normalized: number) => void;
}

const BASS_LABELS = [
  "Bass 808 · Cm",
  "Bass 808 · Ab",
  "Bass 808 · Fm",
  "Bass 808 · G7",
];

function getPrimaryLaneForPattern(
  pattern: Project["patterns"][number] | undefined,
): StudioTrackId {
  if (!pattern || !pattern.score.notes.length) return "Kick";
  const present = new Set(pattern.score.notes.map((n) => n.track));
  if (present.size === 1 && present.has("HiHat")) return "HiHat";
  if (present.has("Kick")) return "Kick";
  if (present.has("Clap")) return "Clap";
  if (present.has("HiHat")) return "HiHat";
  if (present.has("Bass")) return "Bass";
  return "Kick";
}

export function StudioFlPlaylist({
  project,
  selectedTrack,
  tool,
  mutedClipKeys,
  rhodesMuted,
  rhodesSolo,
  rhodesMutedBars,
  meterRef,
  onSelectTool,
  onSelectTrack,
  onAuditionTrack,
  onSelectPattern,
  onAddPattern,
  onPlaceClip,
  onSetCellMute,
  onToggleCellMute,
  onToggleLaneMute,
  onToggleLaneSolo,
  onToggleRhodesMute,
  onToggleRhodesSolo,
  onToggleRhodesBar,
  onSeek,
}: StudioFlPlaylistProps) {
  const { patterns, clips, active, mixer, mode } = project;
  const activePattern = patterns[active];
  const hasHiHat = activePattern?.score.notes.some((n) => n.track === "HiHat");

  const playheadLineRef = useRef<HTMLDivElement>(null);
  const playheadHeadRef = useRef<HTMLDivElement>(null);
  const rulerTrackRef = useRef<HTMLDivElement>(null);
  const laneMeterRefs = useRef<(HTMLSpanElement | null)[]>([]);
  const dragOpRef = useRef<{
    kind: "draw" | "mute" | "unmute";
    trackId?: StudioTrackId;
  } | null>(null);
  const touchedBarsRef = useRef<Set<number>>(new Set());

  // Release playlist drag-paint/erase on global pointerup
  useEffect(() => {
    const clearDrag = () => {
      dragOpRef.current = null;
      touchedBarsRef.current.clear();
    };
    window.addEventListener("pointerup", clearDrag);
    return () => window.removeEventListener("pointerup", clearDrag);
  }, []);

  // 60fps smooth playhead & track mini-VU bar animation without React re-renders
  useEffect(() => {
    let raf = 0;
    const smoothLevels = [0, 0, 0, 0, 0];
    const tick = () => {
      const m = meterRef.current;
      const pct = m.playing
        ? mode === "SONG"
          ? m.position * 100
          : (m.position % 1) * 25
        : m.position * 100;

      if (playheadLineRef.current) {
        playheadLineRef.current.style.left = `${Math.max(0, Math.min(100, pct))}%`;
        playheadLineRef.current.style.opacity =
          m.playing || m.position > 0 ? "1" : "0.75";
      }
      if (playheadHeadRef.current) {
        playheadHeadRef.current.style.left = `${Math.max(0, Math.min(100, pct))}%`;
      }

      for (let i = 0; i < 5; i++) {
        const target = m.playing ? m.laneLevels[i] : 0;
        smoothLevels[i] =
          target > smoothLevels[i]
            ? smoothLevels[i] + (target - smoothLevels[i]) * 0.45
            : smoothLevels[i] * 0.86;
        const el = laneMeterRefs.current[i];
        if (el) {
          el.style.transform = `scaleX(${Math.max(0, Math.min(1, smoothLevels[i]))})`;
        }
      }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [meterRef, mode]);

  function handleRulerPointer(e: React.PointerEvent<HTMLDivElement>) {
    if (!rulerTrackRef.current) return;
    if ((e.target as HTMLElement).closest("button")) return;
    e.preventDefault();
    const rect = rulerTrackRef.current.getBoundingClientRect();
    const prevCursor = document.body.style.cursor;
    const prevSelect = document.body.style.userSelect;
    document.body.style.cursor = "ew-resize";
    document.body.style.userSelect = "none";

    const updateFromClientX = (clientX: number) => {
      const ratio = (clientX - rect.left) / (rect.width || 1);
      onSeek(Math.max(0, Math.min(0.995, ratio)));
    };
    updateFromClientX(e.clientX);

    const onMove = (ev: PointerEvent) => updateFromClientX(ev.clientX);
    const onUp = () => {
      document.body.style.cursor = prevCursor;
      document.body.style.userSelect = prevSelect;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }

  const allTracks: StudioTrackId[] = ["Kick", "Clap", "HiHat", "Bass", "Rhodes"];

  return (
    <section
      className="stPlaylistPanel"
      aria-label="FL Studio Playlist 4 ô nhịp"
    >
      {/* Mini-Toolbar (32px) */}
      <div className="stPlaylistToolbar">
        <div className="stPlToolLeft">
          <span className="stPlEyebrow studioMono">PLAYLIST</span>
          <div
            className="stPlToolGroup"
            role="group"
            aria-label="Công cụ Playlist"
          >
            <button
              type="button"
              className={`stPlToolBtn${tool === "draw" ? " isActive" : ""}`}
              aria-pressed={tool === "draw"}
              title="Đặt clip vào ô trống · Click lên track để bật/tắt âm ô đó [P]"
              onClick={() => onSelectTool("draw")}
            >
              <Pencil />
              <span>Vẽ</span>
              <kbd>P</kbd>
            </button>
            <button
              type="button"
              className={`stPlToolBtn${tool === "erase" ? " isActive" : ""}`}
              aria-pressed={tool === "erase"}
              title="Tắt âm nhanh từng ô track (không làm mất track) [D]"
              onClick={() => onSelectTool("erase")}
            >
              <Eraser />
              <span>Tắt nhanh</span>
              <kbd>D</kbd>
            </button>
            <button
              type="button"
              className={`stPlToolBtn${tool === "mute" ? " isActive" : ""}`}
              aria-pressed={tool === "mute"}
              title="Bật/Tắt âm từng ô track (hoặc Alt+Click) [T]"
              onClick={() => onSelectTool("mute")}
            >
              <Ban />
              <span>Tắt clip</span>
              <kbd>T</kbd>
            </button>
          </div>

          <div className="stPlPatternActions">
            <button
              type="button"
              className="stPlMiniBtn"
              disabled={patterns.length >= 12}
              title="Nhân bản pattern đang chọn"
              onClick={() => onAddPattern("copy")}
            >
              <Copy />
              <span>Nhân bản pattern</span>
            </button>
            <button
              type="button"
              className="stPlMiniBtn"
              disabled={patterns.length >= 12 || !hasHiHat}
              title="Tách HiHat thành Pattern riêng"
              onClick={() => onAddPattern("split")}
            >
              <Scissors />
              <span>Tách HiHat</span>
            </button>
          </div>
        </div>

        <div className="stPlToolRight">
          <span className="stPlHint">
            Click từng ô T1–T5 để bật/tắt âm ô đó · Click đèn xanh để Mute/Solo cả track
          </span>
          <label className="stPlPatternSelect">
            <span className="sr-only">Chọn Pattern</span>
            <select
              aria-label="Pattern"
              value={active}
              onChange={(e) => onSelectPattern(Number(e.target.value))}
            >
              {patterns.map((p, idx) => (
                <option key={idx} value={idx}>
                  {p.name}
                </option>
              ))}
            </select>
          </label>
          <span className="stPlSnapBadge studioMono">Snap: 1 ô</span>
        </div>
      </div>

      {/* Ruler Row (24px) */}
      <div className="stPlRulerRow">
        <div className="stPlRulerCorner studioMono">
          <span>TRACKS · 5</span>
        </div>
        <div
          className="stPlRulerBars"
          ref={rulerTrackRef}
          data-testid="studio-playlist-ruler"
          title="Click hoặc kéo ngang để tua Playhead"
          onPointerDown={handleRulerPointer}
        >
          {[0, 1, 2, 3].map((bar) => (
            <div key={bar} className="stPlBarHead">
              <span className="stPlBarNum studioMono">{bar + 1}</span>
              <span className="stPlBeatTicks" aria-hidden="true">
                <i />
                <i />
                <i />
              </span>
              <button
                type="button"
                className="stPlQuickAddBtn"
                disabled={clips.length >= 24}
                aria-label={`Đặt ô ${bar + 1}`}
                title={`Đặt ${activePattern?.name ?? "Pattern"} vào ô ${bar + 1}`}
                onClick={(e) => {
                  e.stopPropagation();
                  onPlaceClip(bar);
                }}
              >
                +
              </button>
            </div>
          ))}
          <div
            ref={playheadHeadRef}
            className="stPlPlayheadHead"
            aria-hidden="true"
          />
        </div>
      </div>

      {/* 5 Track Lanes */}
      <div className="stPlLanesArea">
        <div className="stPlPlayheadTrack" aria-hidden="true">
          <div ref={playheadLineRef} className="stPlPlayheadLine" />
        </div>

        {allTracks.map((trackId, trackIdx) => {
          const meta = TRACK_META[trackId];
          const isRhodes = Boolean(meta.rhodes);
          const isSelected = selectedTrack === trackId;
          const isMuted = isRhodes ? rhodesMuted : Boolean(mixer[trackIdx]?.mute);
          const isSolo = isRhodes ? rhodesSolo : Boolean(mixer[trackIdx]?.solo);

          return (
            <div
              key={trackId}
              className={`stPlTrackRow${isSelected ? " isSelected" : ""}${isMuted ? " isTrackMuted" : ""}`}
            >
              {/* Track Header (164px) */}
              <div
                className="stPlTrackHeader"
                onClick={() => {
                  onSelectTrack(trackId);
                  onAuditionTrack(trackIdx);
                }}
              >
                <i
                  className="stPlTrackStripe"
                  style={{ background: meta.color }}
                  aria-hidden="true"
                />
                <span className="stPlTrackCode studioMono">{meta.code}</span>
                <strong className="stPlTrackName">{meta.name}</strong>

                <button
                  type="button"
                  className={`stFlLedBtn${isSolo ? " isSolo" : isMuted ? " isMuted" : " isOn"}`}
                  aria-label={
                    isRhodes ? "Mute Rhodes" : `Mute ${lanes[trackIdx]}`
                  }
                  aria-pressed={isMuted}
                  data-solo={isSolo ? "true" : "false"}
                  title="Click trái: Mute · Click phải / Alt+Click: Solo"
                  onClick={(e) => {
                    e.stopPropagation();
                    if (e.altKey) {
                      if (isRhodes) onToggleRhodesSolo();
                      else onToggleLaneSolo(trackIdx);
                    } else if (isRhodes) {
                      onToggleRhodesMute();
                    } else {
                      onToggleLaneMute(trackIdx);
                    }
                  }}
                  onContextMenu={(e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    if (isRhodes) onToggleRhodesSolo();
                    else onToggleLaneSolo(trackIdx);
                  }}
                />

                <span className="stPlMiniVuBg" aria-hidden="true">
                  <span
                    ref={(el) => {
                      laneMeterRefs.current[trackIdx] = el;
                    }}
                    className="stPlMiniVuFill"
                    style={{ background: meta.color }}
                  />
                </span>
              </div>

              {/* 4-Bar Grid Cells */}
              <div className="stPlGridCells">
                {[0, 1, 2, 3].map((bar) => {
                  const isAlt = bar % 2 === 1;

                  if (isRhodes) {
                    const chord = RHODES_BAR_CHORDS[bar];
                    const barMuted = rhodesMutedBars.has(bar) || rhodesMuted;
                    return (
                      <div
                        key={bar}
                        className={`stPlCell${isAlt ? " isAlt" : ""}`}
                      >
                        <div
                          className={`stFlClipBlock isRhodesClip${barMuted ? " isClipMuted" : ""}`}
                          style={
                            {
                              "--clip-accent": meta.color,
                              "--clip-tint": meta.tint,
                            } as React.CSSProperties
                          }
                          title="Click / Alt+Click để bật/tắt hợp âm Rhodes ô này"
                          onClick={() => onToggleRhodesBar(bar)}
                          onContextMenu={(e) => {
                            e.preventDefault();
                            onToggleRhodesBar(bar);
                          }}
                        >
                          <div className="stFlClipHead">
                            <span>{chord.label}</span>
                            {barMuted && (
                              <em className="stClipMuteTag">MUTE</em>
                            )}
                          </div>
                          <div
                            className="stFlClipBody isChordBars"
                            aria-hidden="true"
                          >
                            <span className="stChordBar" />
                            <span className="stChordBar isThin" />
                          </div>
                        </div>
                      </div>
                    );
                  }

                  const matchingClips = clips
                    .map((clip, clipIdx) => ({ clip, clipIdx }))
                    .filter(({ clip }) => {
                      if (clip.bar !== bar) return false;
                      const pat = patterns[clip.pattern];
                      if (!pat) return false;
                      const primary = getPrimaryLaneForPattern(pat);
                      const hasTrackNotes = pat.score.notes.some(
                        (n) => n.track === trackId,
                      );
                      return primary === trackId || hasTrackNotes;
                    });

                  return (
                    <div
                      key={bar}
                      className={`stPlCell${isAlt ? " isAlt" : ""}`}
                      data-bar={bar}
                      data-track={trackId}
                      onContextMenu={(e) => e.preventDefault()}
                      onPointerDown={(e) => {
                        if (e.button === 0 && tool === "draw" && matchingClips.length === 0) {
                          e.preventDefault();
                          dragOpRef.current = { kind: "draw" };
                          touchedBarsRef.current = new Set([bar]);
                          onPlaceClip(bar);
                        }
                      }}
                      onPointerEnter={() => {
                        if (
                          dragOpRef.current?.kind === "draw" &&
                          matchingClips.length === 0 &&
                          !touchedBarsRef.current.has(bar)
                        ) {
                          touchedBarsRef.current.add(bar);
                          onPlaceClip(bar);
                        }
                      }}
                    >
                      {matchingClips.map(({ clip, clipIdx }) => {
                        const pat = patterns[clip.pattern];
                        const primary = getPrimaryLaneForPattern(pat);
                        const isPrimaryDomClip = primary === trackId;
                        const cellKey = `${trackId}:${bar}`;
                        const isCellMuted = mutedClipKeys.has(cellKey);
                        const isClipMuted = isCellMuted || isMuted;
                        const laneNotes = (pat?.score.notes ?? []).filter(
                          (n) => n.track === trackId && n.tick < clip.length,
                        );
                        const clipLabel =
                          trackId === "Bass"
                            ? BASS_LABELS[bar]
                            : `${pat?.name ?? "Pattern"} · ${meta.name}`;

                        return (
                          <div
                            key={`${clipIdx}-${trackId}`}
                            className={`stFlClipBlock${isPrimaryDomClip ? " clip" : ""}${isClipMuted ? " isClipMuted" : ""}${clip.pattern === active ? " isActivePattern" : ""}`}
                            style={
                              {
                                "--clip-accent": meta.color,
                                "--clip-tint": meta.tint,
                              } as React.CSSProperties
                            }
                            title={`Click để bật/tắt âm ${meta.name} ở ô ${bar + 1} (không làm mất track)`}
                            onPointerDown={(e) => {
                              e.stopPropagation();
                              e.preventDefault();
                              if (clip.pattern !== active) {
                                onSelectPattern(clip.pattern);
                              }
                              onSelectTrack(trackId);
                              if (e.button === 2 || tool === "erase") {
                                dragOpRef.current = { kind: "mute", trackId };
                                touchedBarsRef.current = new Set([bar]);
                                onSetCellMute(cellKey, true);
                                return;
                              }
                              if (e.button !== 0) return;
                              const nextMuted = !isCellMuted;
                              dragOpRef.current = {
                                kind: nextMuted ? "mute" : "unmute",
                                trackId,
                              };
                              touchedBarsRef.current = new Set([bar]);
                              onToggleCellMute(cellKey);
                            }}
                            onPointerEnter={() => {
                              const op = dragOpRef.current;
                              if (
                                op &&
                                (op.kind === "mute" || op.kind === "unmute") &&
                                op.trackId === trackId &&
                                !touchedBarsRef.current.has(bar)
                              ) {
                                touchedBarsRef.current.add(bar);
                                onSetCellMute(cellKey, op.kind === "mute");
                              }
                            }}
                            onContextMenu={(e) => {
                              e.preventDefault();
                              e.stopPropagation();
                            }}
                          >
                            <div className="stFlClipHead">
                              <span>{clipLabel}</span>
                              {isClipMuted && (
                                <em className="stClipMuteTag">MUTE</em>
                              )}
                            </div>
                            <div className="stFlClipBody" aria-hidden="true">
                              {laneNotes.map((n, ni) => {
                                const leftPct = (n.tick / 9600) * 100;
                                const widthPct = Math.max(
                                  3.5,
                                  Math.min(24, (n.length / 9600) * 100),
                                );
                                const topPct =
                                  trackId === "Bass"
                                    ? 22 +
                                      ((48 -
                                        Math.min(48, Math.max(28, n.pitch))) /
                                        20) *
                                        52
                                    : 44;
                                return (
                                  <span
                                    key={ni}
                                    className="stClipNoteDash"
                                    style={{
                                      left: `${leftPct}%`,
                                      width: `${widthPct}%`,
                                      top: `${topPct}%`,
                                      background: meta.color,
                                    }}
                                  />
                                );
                              })}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
