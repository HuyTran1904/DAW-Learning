import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { request } from "./http";
import type { Outcome, Project, Room, Score, State, Version } from "./models";
import { lanes, saveBlob, song, wav } from "./song";
import { download } from "./Roll";
import { useStudioLookaheadEngine } from "./studioAudioEngine";
import { StudioAnalogMasterRack } from "./StudioAnalogMasterRack";
import { StudioChannelRack } from "./StudioChannelRack";
import { StudioFlPlaylist } from "./StudioFlPlaylist";
import { StudioHubView } from "./StudioHubView";
import { StudioPianoRollDock } from "./StudioPianoRollDock";
import { StudioProQFxRack } from "./StudioProQFxRack";
import { StudioSslMixer } from "./StudioSslMixer";
import { StudioTransportBar } from "./StudioTransportBar";
import {
  createEmptyMeterSnapshot,
  createInitialTrackStates,
  DEFAULT_OUTBOARD,
  DEFAULT_PROQ_BANDS,
  evaluateMissionChecklist,
  STUDIO_TASKS,
  type OutboardFxState,
  type PlaylistTool,
  type ProQBand,
  type StudioDockTab,
  type StudioTrackId,
  type StudioViewMode,
  type TrackChannelState,
} from "./studioTypes";
import "./styles/studio-workstation.css";

const DOCK_TABS: readonly { id: StudioDockTab; num: string; label: string }[] = [
  { id: "rack", num: "1", label: "Channel Rack & 16-Step" },
  { id: "mixer", num: "2", label: "SSL Console Mixer" },
  { id: "roll", num: "3", label: "Piano Roll MIDI" },
  { id: "proq", num: "4", label: "Pro-Q Spectrum & FX" },
];

interface HistorySnapshot {
  project: Project;
  mutedClipKeys: string[];
}

const MAX_HISTORY = 35;

export function Studio({ refresh }: { refresh: () => void }) {
  const [params, setParams] = useSearchParams();
  const [versions, setVersions] = useState<Version[]>([]);
  const hasExplicitTask = params.has("task") || params.get("view") === "daw";
  const [viewMode, setViewMode] = useState<StudioViewMode>(
    hasExplicitTask ? "daw" : "hub",
  );
  const [dockTab, setDockTab] = useState<StudioDockTab>("rack");

  const taskTuple =
    STUDIO_TASKS.find(([k]) => k === params.get("task")) || STUDIO_TASKS[0];
  const style = params.get("style") === "Trap" ? "Trap" : "R&B";

  useEffect(() => {
    if (params.has("task") || params.get("view") === "daw") {
      setViewMode("daw");
    }
  }, [params]);

  useEffect(() => {
    let alive = true;
    request<Version[]>("versions")
      .then((rows) => {
        if (alive) setVersions(rows.slice(0, 6));
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);

  return (
    <StudioWorkstationInner
      key={taskTuple[0] + style}
      taskTuple={taskTuple}
      style={style}
      versions={versions}
      viewMode={viewMode}
      dockTab={dockTab}
      onChangeView={setViewMode}
      onChangeDockTab={setDockTab}
      onSelectTask={(nextKey, nextStyle) => {
        setParams({ task: nextKey, style: nextStyle });
        setViewMode("daw");
      }}
      refresh={refresh}
    />
  );
}

const EMPTY_PROJECT: Project = {
  style: "R&B",
  mode: "SONG",
  active: 0,
  patterns: [
    {
      name: "Pattern 1",
      score: { ppq: 2400, bpm: 100, beats: 4, unit: 4, notes: [] },
    },
  ],
  clips: [],
  mixer: [
    { volume: 80, mute: false, solo: false },
    { volume: 80, mute: false, solo: false },
    { volume: 80, mute: false, solo: false },
    { volume: 80, mute: false, solo: false },
  ],
};

function StudioWorkstationInner({
  taskTuple,
  style,
  versions,
  viewMode,
  dockTab,
  onChangeView,
  onChangeDockTab,
  onSelectTask,
  refresh,
}: {
  taskTuple: readonly [string, string, string, string];
  style: string;
  versions: Version[];
  viewMode: StudioViewMode;
  dockTab: StudioDockTab;
  onChangeView: (next: StudioViewMode) => void;
  onChangeDockTab: (next: StudioDockTab) => void;
  onSelectTask: (key: string, nextStyle: string) => void;
  refresh: () => void;
}) {
  const [taskKey, taskTitle, taskHint, taskShort] = taskTuple;
  const url = "studio/" + taskKey;

  const [room, setRoom] = useState<Room>();
  const [submitting, setSubmitting] = useState(false);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [exportRate, setExportRate] = useState<44100 | 48000>(48000);
  const [loopOn, setLoopOn] = useState(true);
  const [metronomeOn, setMetronomeOn] = useState(false);
  const [referenceOn, setReferenceOn] = useState(false);
  const [playlistTool, setPlaylistTool] = useState<PlaylistTool>("draw");
  const [selectedTrack, setSelectedTrack] = useState<StudioTrackId>("Clap");
  const [mutedClipKeys, setMutedClipKeys] = useState<Set<string>>(new Set());
  const [rhodesVolume, setRhodesVolume] = useState(74);
  const [rhodesMuted, setRhodesMuted] = useState(false);
  const [rhodesSolo, setRhodesSolo] = useState(false);
  const [rhodesMutedBars, setRhodesMutedBars] = useState<Set<number>>(
    new Set(),
  );
  const [masterGainDb, setMasterGainDb] = useState(0);
  const [trackStates, setTrackStates] = useState<
    Record<StudioTrackId, TrackChannelState>
  >(() => createInitialTrackStates());
  const [eqBands, setEqBands] = useState<ProQBand[]>(() =>
    DEFAULT_PROQ_BANDS.map((b) => ({ ...b })),
  );
  const [outboard, setOutboard] = useState<OutboardFxState>({
    ...DEFAULT_OUTBOARD,
  });

  // Undo / Redo stacks (min 25 steps -> capped at 35)
  const undoStackRef = useRef<HistorySnapshot[]>([]);
  const redoStackRef = useRef<HistorySnapshot[]>([]);

  // Serialized revision-safe save queue so rapid drag-paint never hits 409 conflict
  const revisionRef = useRef(0);
  const latestProjectRef = useRef<Project | null>(null);
  const saveInFlightRef = useRef(false);
  const pendingFlushRef = useRef(false);

  const attemptRef = useRef("");
  const meterRef = useRef(createEmptyMeterSnapshot());
  const dockTabsWrapRef = useRef<HTMLDivElement>(null);
  const [dockSliderStyle, setDockSliderStyle] = useState<{
    left: number;
    width: number;
  }>({ left: 3, width: 170 });

  const project = room?.draft.project ?? EMPTY_PROJECT;
  const targetProject = room?.target ?? EMPTY_PROJECT;

  const engine = useStudioLookaheadEngine(
    {
      project,
      target: targetProject,
      loopOn,
      metronomeOn,
      referenceOn,
      mutedClipKeys,
      rhodesVolume,
      rhodesMuted,
      rhodesSolo,
      rhodesMutedBars,
      masterGainDb,
      trackStates,
      eqBands,
      outboard,
    },
    meterRef,
  );

  function load() {
    request<Room>(url + "?style=" + encodeURIComponent(style))
      .then((loaded) => {
        revisionRef.current = loaded.draft.revision;
        latestProjectRef.current = loaded.draft.project;
        undoStackRef.current = [];
        redoStackRef.current = [];
        setRoom(loaded);
      })
      .catch(() => setStatus("Không mở được dự án"));
  }

  useEffect(load, [url, style]);

  // Measure active Dock tab for smooth 190ms sliding pill
  useLayoutEffect(() => {
    const wrap = dockTabsWrapRef.current;
    if (!wrap) return;
    const activeBtn = wrap.querySelector<HTMLButtonElement>(
      `button[data-tab="${dockTab}"]`,
    );
    if (activeBtn) {
      setDockSliderStyle({
        left: activeBtn.offsetLeft,
        width: activeBtn.offsetWidth,
      });
    }
  }, [dockTab, viewMode, room]);

  const playback = useMemo(
    () => (room ? song(room.draft.project) : null),
    [room],
  );
  const activeLaneSet = useMemo(
    () => new Set((playback?.notes ?? []).map((n) => n.track)),
    [playback],
  );
  const checklist = useMemo(
    () => (room ? evaluateMissionChecklist(taskKey, room.draft.project) : []),
    [taskKey, room],
  );

  async function flushSaveQueue() {
    if (saveInFlightRef.current) {
      pendingFlushRef.current = true;
      return;
    }
    const nextProj = latestProjectRef.current;
    if (!nextProj) return;
    saveInFlightRef.current = true;
    pendingFlushRef.current = false;
    setStatus("Đang lưu…");
    try {
      const saved = await request<State>(url, "PUT", {
        project: nextProj,
        revision: revisionRef.current,
      });
      revisionRef.current = saved.revision;
      setRoom((prev) =>
        prev
          ? {
              ...prev,
              draft: {
                project: latestProjectRef.current ?? saved.project,
                revision: saved.revision,
              },
              last: null,
            }
          : prev,
      );
      setStatus("Đã lưu dự án");
    } catch (e) {
      setStatus(
        e instanceof Error && e.message === "conflict"
          ? "Xung đột · Tải lại để dùng bản đã lưu"
          : "Chưa lưu",
      );
    } finally {
      saveInFlightRef.current = false;
      if (pendingFlushRef.current) {
        pendingFlushRef.current = false;
        void flushSaveQueue();
      }
    }
  }

  function pushHistory(snapProject: Project, snapMuted: Set<string>) {
    undoStackRef.current.push({
      project: structuredClone(snapProject),
      mutedClipKeys: [...snapMuted],
    });
    if (undoStackRef.current.length > MAX_HISTORY) {
      undoStackRef.current.shift();
    }
    redoStackRef.current = [];
  }

  function commitProject(
    next: Project,
    options?: { recordHistory?: boolean; nextMuted?: Set<string> },
  ) {
    if (!room) return;
    const recordHistory = options?.recordHistory ?? true;
    if (recordHistory) {
      pushHistory(room.draft.project, mutedClipKeys);
    }
    if (options?.nextMuted) {
      setMutedClipKeys(options.nextMuted);
    }
    attemptRef.current = "";
    setError("");
    latestProjectRef.current = next;
    setRoom((prev) =>
      prev
        ? {
            ...prev,
            draft: { project: next, revision: revisionRef.current },
            last: null,
          }
        : prev,
    );
    void flushSaveQueue();
  }

  function change(fn: (copy: Project) => void, recordHistory = true) {
    if (!room) return;
    const base = latestProjectRef.current ?? room.draft.project;
    const copy = structuredClone(base);
    fn(copy);
    commitProject(copy, { recordHistory });
  }

  function performUndo() {
    if (!room || undoStackRef.current.length === 0) return;
    const currentProj = latestProjectRef.current ?? room.draft.project;
    redoStackRef.current.push({
      project: structuredClone(currentProj),
      mutedClipKeys: [...mutedClipKeys],
    });
    const prev = undoStackRef.current.pop()!;
    commitProject(prev.project, {
      recordHistory: false,
      nextMuted: new Set(prev.mutedClipKeys),
    });
    setStatus("Đã hoàn tác");
  }

  function performRedo() {
    if (!room || redoStackRef.current.length === 0) return;
    const currentProj = latestProjectRef.current ?? room.draft.project;
    undoStackRef.current.push({
      project: structuredClone(currentProj),
      mutedClipKeys: [...mutedClipKeys],
    });
    const next = redoStackRef.current.pop()!;
    commitProject(next.project, {
      recordHistory: false,
      nextMuted: new Set(next.mutedClipKeys),
    });
    setStatus("Đã làm lại");
  }

  function toggleReferenceAb() {
    if (!engine.playing) {
      setReferenceOn(true);
      engine.startPlayback();
    } else {
      // Seamless A/B switching WITHOUT stopping playback!
      setReferenceOn((v) => !v);
    }
  }

  // Complete Studio Keyboard Shortcuts (ignored inside inputs/selects/textareas)
  useEffect(() => {
    if (viewMode !== "daw" || !room) return;
    function onKeyDown(e: KeyboardEvent) {
      const el = e.target as HTMLElement | null;
      if (
        el &&
        (el.tagName === "INPUT" ||
          el.tagName === "TEXTAREA" ||
          el.tagName === "SELECT" ||
          el.isContentEditable)
      ) {
        return;
      }

      // Undo / Redo (Ctrl+Z / Ctrl+Shift+Z / Ctrl+Y)
      if ((e.ctrlKey || e.metaKey) && !e.altKey) {
        const key = e.key.toLowerCase();
        if (key === "z" && !e.shiftKey) {
          e.preventDefault();
          performUndo();
          return;
        }
        if ((key === "z" && e.shiftKey) || key === "y") {
          e.preventDefault();
          performRedo();
          return;
        }
        return;
      }
      if (e.altKey) return;

      if (e.code === "Space") {
        e.preventDefault();
        engine.togglePlay();
      } else if (e.key === "Home") {
        e.preventDefault();
        engine.rewind();
      } else if (e.key === "1") {
        e.preventDefault();
        onChangeDockTab("rack");
      } else if (e.key === "2") {
        e.preventDefault();
        onChangeDockTab("mixer");
      } else if (e.key === "3") {
        e.preventDefault();
        onChangeDockTab("roll");
      } else if (e.key === "4") {
        e.preventDefault();
        onChangeDockTab("proq");
      } else if (e.key === "p" || e.key === "P") {
        e.preventDefault();
        setPlaylistTool("draw");
      } else if (e.key === "d" || e.key === "D") {
        e.preventDefault();
        setPlaylistTool("erase");
      } else if (e.key === "t" || e.key === "T") {
        e.preventDefault();
        setPlaylistTool("mute");
      } else if (e.key === "m" || e.key === "M") {
        e.preventDefault();
        toggleReferenceAb();
      } else if (e.key === "l" || e.key === "L") {
        e.preventDefault();
        setLoopOn((v) => !v);
      } else if (e.key === "Escape") {
        const openDialog = document.querySelector(
          '.calmStudioWorkstation [role="dialog"]',
        );
        if (!openDialog) {
          engine.stop(true);
        }
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  });

  if (!room || !playback) {
    return (
      <div className="calmStudioWorkstation stLoadingScreen">
        {status ? (
          <div className="stLoadErrorBox">
            <p>{status}</p>
            <button type="button" className="stPrimaryCta" onClick={load}>
              Thử lại
            </button>
          </div>
        ) : (
          <p className="stLoadingText studioMono">
            Đang khởi động Studio Workstation…
          </p>
        )}
      </div>
    );
  }

  const { initial, last } = room;
  const { patterns, clips, active, mixer, mode } = project;
  const activePattern = patterns[active];
  const score = activePattern.score;
  const defaultBpm = initial.patterns[0]?.score.bpm || 100;

  async function loadFile(file: File) {
    if (!file.size || file.size > 65536) {
      setError("Chọn tệp từ 1 byte đến 64 KiB.");
      return;
    }
    try {
      const isMidi = /\.midi?$/i.test(file.name);
      const response = await fetch(
        "/api/v1/studio/import/" +
          (isMidi ? "midi?style=" + encodeURIComponent(style) : "project"),
        {
          method: "POST",
          headers: {
            "x-classroom": "1",
            "content-type": isMidi ? "audio/midi" : "application/json",
          },
          body: file,
        },
      );
      if (!response.ok) throw Error();
      const checked: Project = await response.json();
      if (checked.style !== style) {
        setError("Chọn phong cách " + checked.style + " trước khi mở lại.");
        return;
      }
      if (confirm("Thay bản nháp đang mở bằng tệp đã kiểm tra?")) {
        onChangeDockTab("rack");
        commitProject(checked);
      }
    } catch {
      setError("Không mở được tệp. Kiểm tra định dạng, PPQ và kênh MIDI.");
    }
  }

  function setStepState(laneIdx: number, stepIdx: number, enable: boolean) {
    change((p) => {
      const notes = p.patterns[active].score.notes;
      const idx = notes.findIndex(
        (n) => n.track === lanes[laneIdx] && n.tick === 600 * stepIdx,
      );
      if (!enable && idx >= 0) {
        notes.splice(idx, 1);
      } else if (enable && idx < 0) {
        notes.push({
          track: lanes[laneIdx],
          pitch: [36, 39, 42, 33][laneIdx],
          tick: stepIdx * 600,
          length: laneIdx === 3 ? Math.min(2400, 9600 - stepIdx * 600) : 400,
          velocity: laneIdx === 2 && stepIdx % 2 ? 68 : 96,
        });
      }
    });
  }

  function addPattern(kind: "new" | "copy" | "split") {
    change((p) => {
      const copy = structuredClone(activePattern);
      copy.name =
        kind === "split" ? "HiHat" : "Pattern " + (patterns.length + 1);
      if (kind === "new") copy.score.notes = [];
      if (kind === "split") {
        copy.score.notes = copy.score.notes.filter((n) => n.track === "HiHat");
        p.patterns[active].score.notes = score.notes.filter(
          (n) => n.track !== "HiHat",
        );
        p.clips.push(
          ...clips
            .filter((c) => c.pattern === active)
            .map((c) => ({ ...c, pattern: patterns.length })),
        );
      }
      p.active = p.patterns.length;
      p.patterns.push(copy);
    });
  }

  function savePianoScore(next: Score) {
    if (next.ppq !== 2400 || next.notes.some((n) => n.track === "Piano")) {
      setError("Phòng DAW chỉ nhận bộ trống và bass, PPQ 2400.");
      return;
    }
    change((p) => {
      p.patterns[active].score = next;
      p.patterns.forEach((x) => (x.score.bpm = next.bpm));
    });
  }

  async function submitMission() {
    if (!room) return;
    engine.stop(true);
    setSubmitting(true);
    setError("");
    attemptRef.current ||= crypto.randomUUID();
    try {
      // Wait briefly if a save is still flushing so server validates latest revision
      while (saveInFlightRef.current) {
        await new Promise((r) => setTimeout(r, 35));
      }
      const stateToSend: State = {
        project: latestProjectRef.current ?? room.draft.project,
        revision: revisionRef.current,
      };
      const result = await request<Outcome>(url + "/check", "POST", {
        state: stateToSend,
        attempt_id: attemptRef.current,
      });
      setRoom((prev) => (prev ? { ...prev, last: result } : prev));
      refresh();
    } catch {
      setError("Không ghi được kết quả. Thử lại.");
    } finally {
      setSubmitting(false);
    }
  }

  function updateTrackFx(
    track: StudioTrackId,
    patch: Partial<TrackChannelState>,
  ) {
    setTrackStates((prev) => ({
      ...prev,
      [track]: { ...prev[track], ...patch },
    }));
  }

  const canCheck =
    !last &&
    taskKey !== "free" &&
    !status.startsWith("Xung") &&
    status !== "Chưa lưu";

  return (
    <div className="calmStudioWorkstation">
      {/* Top Hardware Transport Bar (48px) */}
      <StudioTransportBar
        viewMode={viewMode}
        onChangeView={onChangeView}
        playing={engine.playing}
        referenceOn={referenceOn}
        mode={mode}
        position={engine.position}
        bpm={score.bpm}
        defaultBpm={defaultBpm}
        loopOn={loopOn}
        metronomeOn={metronomeOn}
        taskKey={taskKey}
        taskShort={taskShort}
        style={style}
        canCheck={canCheck}
        busy={submitting}
        exportRate={exportRate}
        hasNotes={playback.notes.length > 0}
        activeLaneSet={activeLaneSet}
        onRewind={engine.rewind}
        onStop={() => engine.stop(true)}
        onTogglePlay={engine.togglePlay}
        onToggleLoop={() => setLoopOn((v) => !v)}
        onToggleMetronome={() => setMetronomeOn((v) => !v)}
        onToggleReference={toggleReferenceAb}
        onChangeBpm={(nextBpm) =>
          change((p) => {
            p.patterns.forEach((pat) => {
              pat.score.bpm = nextBpm;
            });
          })
        }
        onSelectTask={onSelectTask}
        onChangeRate={setExportRate}
        onExportWav={() => saveBlob(wav(project, exportRate), "daw.wav")}
        onExportMidi={() =>
          download("studio/export/midi", project, "daw.mid").catch(() =>
            setError("Không xuất được MIDI. Kiểm tra nốt chồng."),
          )
        }
        onExportJson={() =>
          saveBlob(
            new Blob([JSON.stringify(project)], { type: "application/json" }),
            "project.json",
          )
        }
        onExportStem={(lane) =>
          saveBlob(wav(project, exportRate, lane), `${mode}-${lane}.wav`)
        }
        onImportFile={(file) => void loadFile(file)}
        onResetTask={() => {
          if (confirm("Làm lại từ đầu?")) {
            onChangeDockTab("rack");
            commitProject(structuredClone(initial), {
              recordHistory: true,
              nextMuted: new Set(),
            });
          }
        }}
        onCheckMission={() => void submitMission()}
      />

      {/* Non-blocking status / alert bar */}
      {(engine.deviceError || error) && (
        <div className="stAlertStrip" role="alert">
          <span>{engine.deviceError || error}</span>
          <button type="button" onClick={() => setError("")}>
            Đóng
          </button>
        </div>
      )}

      {/* Main Viewport: Hub OR Locked 2-Column DAW Workstation */}
      {viewMode === "hub" ? (
        <StudioHubView
          taskTitle={taskTitle}
          style={style}
          bpm={score.bpm}
          versions={versions}
          onOpenDaw={(tab) => {
            onChangeDockTab(tab);
            onChangeView("daw");
          }}
        />
      ) : (
        <div className="stDawSplitGrid">
          {/* Left/Center Main Column (~76%) */}
          <div className="stDawMainCol">
            {/* Top Tier: FL Studio Style Playlist */}
            <StudioFlPlaylist
              project={project}
              selectedTrack={selectedTrack}
              tool={playlistTool}
              mutedClipKeys={mutedClipKeys}
              rhodesMuted={rhodesMuted}
              rhodesSolo={rhodesSolo}
              rhodesMutedBars={rhodesMutedBars}
              meterRef={meterRef}
              onSelectTool={setPlaylistTool}
              onSelectTrack={setSelectedTrack}
              onAuditionTrack={(idx) => engine.auditionLane(idx)}
              onSelectPattern={(idx) =>
                change(
                  (p) => {
                    p.active = idx;
                  },
                  false,
                )
              }
              onAddPattern={addPattern}
              onPlaceClip={(bar) =>
                change((p) => {
                  if (p.clips.length < 24) {
                    p.clips.push({ pattern: active, bar, length: 9600 });
                  }
                })
              }
              onSetCellMute={(cellKey, muted) => {
                if (mutedClipKeys.has(cellKey) === muted) return;
                pushHistory(
                  latestProjectRef.current ?? project,
                  mutedClipKeys,
                );
                setMutedClipKeys((prev) => {
                  const next = new Set(prev);
                  if (muted) next.add(cellKey);
                  else next.delete(cellKey);
                  return next;
                });
              }}
              onToggleCellMute={(cellKey) => {
                pushHistory(
                  latestProjectRef.current ?? project,
                  mutedClipKeys,
                );
                setMutedClipKeys((prev) => {
                  const next = new Set(prev);
                  if (next.has(cellKey)) next.delete(cellKey);
                  else next.add(cellKey);
                  return next;
                });
              }}
              onToggleLaneMute={(laneIdx) =>
                change((p) => {
                  p.mixer[laneIdx].mute = !p.mixer[laneIdx].mute;
                })
              }
              onToggleLaneSolo={(laneIdx) =>
                change((p) => {
                  p.mixer[laneIdx].solo = !p.mixer[laneIdx].solo;
                })
              }
              onToggleRhodesMute={() => setRhodesMuted((v) => !v)}
              onToggleRhodesSolo={() => setRhodesSolo((v) => !v)}
              onToggleRhodesBar={(bar) =>
                setRhodesMutedBars((prev) => {
                  const next = new Set(prev);
                  if (next.has(bar)) next.delete(bar);
                  else next.add(bar);
                  return next;
                })
              }
              onSeek={engine.seek}
            />

            {/* Bottom Tier: 4-Mode Studio Hardware Dock */}
            <section
              className="stHardwareDock"
              aria-label="Studio Hardware Dock 4 chế độ"
            >
              <div className="stDockHeaderBar">
                <div
                  className="stDockTabs"
                  role="tablist"
                  ref={dockTabsWrapRef}
                >
                  <span
                    className="stDockSlider"
                    style={{
                      transform: `translateX(${dockSliderStyle.left}px)`,
                      width: `${dockSliderStyle.width}px`,
                    }}
                    aria-hidden="true"
                  />
                  {DOCK_TABS.map((t) => {
                    const isActive = dockTab === t.id;
                    const ariaLabel =
                      t.id === "roll"
                        ? "Piano Roll"
                        : t.id === "rack" && dockTab === "roll"
                          ? "Về lưới bước"
                          : undefined;
                    return (
                      <button
                        key={t.id}
                        type="button"
                        role="tab"
                        data-tab={t.id}
                        aria-selected={isActive}
                        aria-label={ariaLabel}
                        className={`stDockTabBtn${isActive ? " isActive" : ""}`}
                        onClick={() => onChangeDockTab(t.id)}
                      >
                        <span className="stDockNum studioMono">[{t.num}]</span>
                        <span>{t.label}</span>
                      </button>
                    );
                  })}
                </div>

                <div className="stDockRightMeta">
                  <span role="status" className="stSaveStatus studioMono">
                    {status}
                  </span>
                  {status === "Chưa lưu" && (
                    <button
                      type="button"
                      className="stPlMiniBtn"
                      onClick={() => void flushSaveQueue()}
                    >
                      Thử lưu lại
                    </button>
                  )}
                  <div
                    className="stPatSongSwitch"
                    role="group"
                    aria-label="Chế độ phát PAT hoặc SONG"
                  >
                    {(["PAT", "SONG"] as const).map((m) => (
                      <button
                        key={m}
                        type="button"
                        aria-pressed={mode === m}
                        className={mode === m ? "isActive" : ""}
                        onClick={() =>
                          change(
                            (p) => {
                              p.mode = m;
                            },
                            false,
                          )
                        }
                      >
                        {m}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="stDockBody" key={dockTab}>
                {dockTab === "rack" && (
                  <StudioChannelRack
                    score={score}
                    mode={mode}
                    selectedTrack={selectedTrack}
                    trackState={trackStates[selectedTrack]}
                    meterRef={meterRef}
                    onSelectTrack={setSelectedTrack}
                    onAuditionTrack={(idx) => engine.auditionLane(idx)}
                    onSetStep={setStepState}
                    onUpdateTrackFx={updateTrackFx}
                  />
                )}
                {dockTab === "mixer" && (
                  <StudioSslMixer
                    mixer={mixer}
                    rhodesVolume={rhodesVolume}
                    rhodesMuted={rhodesMuted}
                    rhodesSolo={rhodesSolo}
                    masterGainDb={masterGainDb}
                    trackStates={trackStates}
                    meterRef={meterRef}
                    onChangeVolume={(laneIdx, volume) =>
                      change((p) => {
                        p.mixer[laneIdx].volume = volume;
                      })
                    }
                    onToggleMute={(laneIdx) =>
                      change((p) => {
                        p.mixer[laneIdx].mute = !p.mixer[laneIdx].mute;
                      })
                    }
                    onToggleSolo={(laneIdx) =>
                      change((p) => {
                        p.mixer[laneIdx].solo = !p.mixer[laneIdx].solo;
                      })
                    }
                    onChangeRhodesVolume={setRhodesVolume}
                    onToggleRhodesMute={() => setRhodesMuted((v) => !v)}
                    onToggleRhodesSolo={() => setRhodesSolo((v) => !v)}
                    onChangeMasterDb={setMasterGainDb}
                    onUpdateTrackFx={updateTrackFx}
                  />
                )}
                {dockTab === "roll" && (
                  <StudioPianoRollDock
                    score={score}
                    mode={mode}
                    busy={submitting}
                    meterRef={meterRef}
                    onSave={savePianoScore}
                    onAuditionPitch={engine.auditionPitch}
                  />
                )}
                {dockTab === "proq" && (
                  <StudioProQFxRack
                    bands={eqBands}
                    outboard={outboard}
                    meterRef={meterRef}
                    onChangeBands={setEqBands}
                    onChangeOutboard={(patch) =>
                      setOutboard((prev) => ({ ...prev, ...patch }))
                    }
                  />
                )}
              </div>
            </section>
          </div>

          {/* Fixed Right Column (300px): Analog Master Rack */}
          <StudioAnalogMasterRack
            meterRef={meterRef}
            taskTitle={taskTitle}
            taskHint={taskHint}
            checklist={checklist}
            last={last}
          />
        </div>
      )}
    </div>
  );
}
