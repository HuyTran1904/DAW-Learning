import { localProof } from "./localWave17";
import { decodeLocal, channels } from "./region17";
import { inspectPcm } from "./pcm10";
import { type AudioPair } from "./productionAudio";
import type { WaveProof } from "./models";

export async function readMedia(file: File) {
  const proof = await localProof(file, "A");
  const buffer = await decodeLocal(file, proof);
  const pcm = channels(buffer);
  const rms = pcm.map((x) => inspectPcm(x).rms);
  const parts = [0, 1, 2].map((i) => {
    const c = pcm[0].subarray(
      Math.floor((buffer.length * i) / 3),
      Math.floor((buffer.length * (i + 1)) / 3),
    );
    let diff = 0;
    for (let j = 1; j < c.length; j++) diff += (c[j] - c[j - 1]) ** 2;
    return { rms: inspectPcm(c).rms, change: Math.sqrt(diff / c.length) };
  });
  const duplicated =
    pcm.length === 2 && pcm[0].every((v, i) => v === pcm[1][i]);
  return {
    proof,
    parts,
    duplicated,
    rms,
    audio: { channels: pcm, rate: proof.rate },
  };
}
function openMedia() {
  return new Promise<IDBDatabase>((resolve, reject) => {
    const q = indexedDB.open("local-production-media", 1);
    q.onupgradeneeded = () => q.result.createObjectStore("wave");
    q.onsuccess = () => resolve(q.result);
    q.onerror = () => reject(q.error);
  });
}

export async function cacheMedia(
  files: Map<string, File>,
  signal: AbortSignal,
) {
  const db = await openMedia();
  const added: string[] = [];
  try {
    signal.throwIfAborted();
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction("wave", "readwrite"),
        store = tx.objectStore("wave");
      const abort = () => {
        try {
          tx.abort();
        } catch {
          /* already completed */
        }
      };
      signal.addEventListener("abort", abort, { once: true });
      tx.oncomplete = () => {
        signal.removeEventListener("abort", abort);
        resolve();
      };
      tx.onabort = () => {
        signal.removeEventListener("abort", abort);
        reject(Error("Không đủ chỗ lưu WAV hoặc đã hủy nhập."));
      };
      files.forEach((file, key) => {
        const q = store.count(key);
        q.onsuccess = () => {
          if (!q.result) {
            store.add(file, key);
            added.push(key);
          }
        };
      });
    });
  } finally {
    db.close();
  }
  return added;
}
// Called only for new cache entries from a rejected batch. Old keys are never deleted.
export async function discardBatch(keys: string[], stamp: number) {
  if (!keys.length) return;
  const db = await openMedia();
  try {
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction("wave", "readwrite"),
        store = tx.objectStore("wave");
      tx.oncomplete = () => resolve();
      tx.onabort = () => reject(Error("Không dọn được bộ đệm âm thanh."));
      for (const key of keys) {
        const file = store.get(key);
        file.onsuccess = () => {
          if (
            file.result?.lastModified === stamp &&
            file.result?.name === "nguon.wav"
          )
            store.delete(key);
        };
      }
    });
  } finally {
    db.close();
  }
}
export async function mediaFile(digest: string, input?: File): Promise<File> {
  const db = await openMedia();
  try {
    return await new Promise<File>((resolve, reject) => {
      const t = db.transaction("wave", input ? "readwrite" : "readonly");
      const store = t.objectStore("wave");
      const key = input ? store.put(input, digest) : store.get(digest);
      t.oncomplete = () =>
        input || key.result
          ? resolve(input ?? key.result)
          : reject(Error("Chọn lại tệp nguồn trên máy này."));
      t.onabort = () => reject(Error("Không đủ chỗ lưu WAV cục bộ."));
    });
  } finally {
    db.close();
  }
}
export const mediaKey = (w: WaveProof) =>
  [w.digest, w.rate, w.channels, w.subtype].join("-");
export async function sourceAudio(w: WaveProof): Promise<AudioPair> {
  const f = await mediaFile(mediaKey(w)).catch(() => mediaFile(w.digest));
  const a = await readMedia(f);
  if (mediaKey(a.proof) !== mediaKey(w)) throw Error("Sai phiên bản nguồn.");
  return a.audio;
}
export function report(a: Awaited<ReturnType<typeof readMedia>>) {
  const db = (x: number) => (x > 0 ? (20 * Math.log10(x)).toFixed(1) : "−∞");
  return (
    a.proof.seconds.toFixed(2) +
    " s · RMS kênh đầu theo ba phần (dBFS) " +
    a.parts.map((p) => db(p.rms)).join(" / ") +
    " · chênh mẫu liền kề (RMS) " +
    a.parts.map((p) => p.change.toFixed(4)).join(" / ") +
    ". So vùng sáng bằng tai, chỉ số còn phụ thuộc mức tín hiệu."
  );
}
