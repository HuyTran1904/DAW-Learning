import {
  createContext,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { decodeLocal, shape, type Track } from "./region17";
import { localProof } from "./localWave17";
import { markers, pair, seconds, type Slot } from "./evidence17";
import { answers, type Desk } from "./work16";

type Tracks = Partial<Record<Slot, Track>>;
const Local = createContext<{
  played: Record<string, string>;
  record: (key: string, id: string) => void;
  tracks: Tracks;
  put: (slot: Slot, track: Track) => void;
} | null>(null);

export function AudioSession({ children }: { children: ReactNode }) {
  const cache = useRef<Tracks>({});
  const [played, mark] = useState<Record<string, string>>({});
  function record(key: string, id: string) {
    mark((old) => ({ ...old, [key]: id }));
  }
  const [tracks, set] = useState<Tracks>({});
  useEffect(
    () => () => {
      for (const t of Object.values(cache.current)) URL.revokeObjectURL(t.url);
      cache.current = {};
    },
    [],
  );
  function put(slot: Slot, track: Track) {
    const old = cache.current[slot];
    if (old) URL.revokeObjectURL(old.url);
    if (old?.proof.digest !== track.proof.digest) mark({});
    cache.current = { ...cache.current, [slot]: track };
    set(cache.current);
  }
  return (
    <Local.Provider value={{ tracks, put, played, record }}>
      {children}
    </Local.Provider>
  );
}
export function useTracks(desk: Desk, slots: Slot[], stop: () => void) {
  const { tracks, put } = useContext(Local)!;
  const latest = useRef(desk);
  const controller = useRef<AbortController | null>(null);
  const [error, fail] = useState("");
  const [loading, wait] = useState("");
  const measuring = desk.measuring;
  useEffect(() => {
    latest.current = desk;
  }, [desk]);
  useEffect(
    () => () => {
      controller.current?.abort();
      controller.current = null;
      measuring(false);
    },
    [measuring],
  );
  async function measure(slot: Slot, file: File) {
    stop();
    controller.current?.abort();
    const job = (controller.current = new AbortController());
    const timer = setTimeout(() => job.abort(), 45000);
    fail("");
    wait(slot);
    measuring(true);
    try {
      const proof = await localProof(file, slot, job.signal);
      const current = tracks[slot];
      const cached =
        current &&
        current.proof.digest === proof.digest &&
        current.proof.rate === proof.rate &&
        current.proof.channels === proof.channels;
      const buffer = cached ? current.buffer : await decodeLocal(file, proof);
      const path = cached ? current.shape : await shape(buffer, job.signal);
      const now = latest.current;
      if (
        job.signal.aborted ||
        controller.current !== job ||
        now.log !== desk.log ||
        now.busy
      )
        throw Error();
      const old = now.data.waves.find((w) => w.slot === slot);
      const rest = now.data.waves.filter((w) => w.slot !== slot);
      if (rest.some((w) => w.digest === proof.digest))
        throw Error("Trùng nội dung dù đổi tên. Chọn một bản xuất khác.");
      if (
        old?.digest !== proof.digest ||
        old.rate !== proof.rate ||
        old.channels !== proof.channels ||
        old.seconds !== proof.seconds
      )
        now.change({ ...now.data, waves: [...rest, proof] });
      put(slot, { proof, buffer, shape: path, url: URL.createObjectURL(file) });
    } catch (e) {
      if (controller.current === job)
        fail(
          (e instanceof Error && !(e instanceof DOMException) && e.message
            ? e.message
            : "Chưa đọc được WAV. Thử PCM 24 bit và kiểm tra kết nối với ứng dụng.") +
            " Giữ nguyên nháp và tệp trước. Vẫn có thể ghi chép trong DAW.",
        );
    } finally {
      clearTimeout(timer);
      if (controller.current === job) {
        controller.current = null;
        wait("");
        measuring(false);
      }
    }
  }
  return {
    measure,
    error,
    loading,
    tracks: slots.map((slot) => {
      const t = tracks[slot],
        w = desk.data.waves.find((x) => x.slot === slot);
      return t &&
        w &&
        t.proof.digest === w.digest &&
        t.proof.rate === w.rate &&
        t.proof.channels === w.channels
        ? t
        : undefined;
    }),
  };
}

/** Transient playback progress. Never a claim about what a person heard. */
export function useAudition(desk: Desk, c: boolean) {
  const { played, record } = useContext(Local)!;
  const v = answers(desk.data),
    slots = pair(v, c);
  const points = markers(v, c, desk.log?.key.kind ?? "demo");
  const id = JSON.stringify([
    slots.map((s) => desk.data.waves.find((w) => w.slot === s)?.digest),
    points.map((p) => p.map(seconds)),
    v[c ? "lengthC" : "lengthAB"] ?? "4",
    c ? v.refAB : null,
  ]);
  const keys = points.flatMap((_, p) =>
    slots.map(
      (s) => s + " " + (p ? "đối chứng" : c ? "mốc sửa" : "mốc chuyển"),
    ),
  );
  return {
    remaining: keys.filter((k) => played[k] !== id),
    record: (i: number, control: boolean) =>
      record(keys[(control ? 2 : 0) + i], id),
  };
}
