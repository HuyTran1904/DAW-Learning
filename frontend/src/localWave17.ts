import type { WaveProof } from "./models";
export async function localProof(
  file: File,
  slot: WaveProof["slot"],
  signal?: AbortSignal,
): Promise<WaveProof> {
  if (file.size > 96 * 1024 ** 2)
    throw Error("Tệp quá lớn. Xuất WAV dưới 96 MiB.");
  if (!/\.wav$/i.test(file.name))
    throw Error("Định dạng chưa hỗ trợ. Xuất WAV PCM.");
  const result = await fetch("/api/v1/self/wave?slot=" + slot, {
    method: "POST",
    headers: { "x-classroom": "1" },
    body: file,
    signal: signal ?? AbortSignal.timeout(30000),
  });
  if (!result.ok)
    throw Error(
      "Không đọc được tệp. Xuất lại WAV PCM mono hoặc stereo, tối đa 5 phút.",
    );
  return result.json();
}
