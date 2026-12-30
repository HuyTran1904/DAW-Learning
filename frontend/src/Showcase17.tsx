import { useEffect, useState } from "react";
import { answers, type Desk } from "./work16";
import { Fields } from "./WorkParts";
import { saveBlob } from "./song";
import { oldEvidence, pair } from "./evidence17";
import {
  shareFields,
  unsafeNote,
  pageHTML,
  bundle,
  cleanWave,
} from "./share17";
import type { WaveProof, WorkVersion } from "./models";

export function Showcase({ desk }: { desk: Desk }) {
  const saved = desk.log?.versions.at(-1);
  const v = answers(desk.data),
    missing = shareFields.filter(([k]) => !v[k]?.trim());
  const unsafe = shareFields.some(([k]) => unsafeNote(v[k] ?? ""));
  const stale = oldEvidence(desk.data);
  return (
    <section>
      <h2>Trang giới thiệu · Dự án mô phỏng</h2>
      <p>
        Chỉ những ô công khai bên dưới sẽ xuất hiện. Viết bằng lời của bạn. Ở
        mốc nào người nghe nhận ra thay đổi? Vì sao giữ hoặc bỏ C? Tránh tên,
        giá, đường dẫn và thông tin liên hệ.
      </p>
      <Fields
        desk={desk}
        items={shareFields.map(([key, label]) => [key, "Công khai · " + label])}
      />
      {unsafe && (
        <p role="alert">
          Bỏ đường dẫn, mã tệp hoặc địa chỉ riêng trước khi xuất.
        </p>
      )}
      {stale && (
        <p className="caution17">
          Minh chứng chưa khớp. Hãy kiểm lại bản nghe trước khi giới thiệu.
        </p>
      )}
      {missing.length > 0 && (
        <p>Để xuất, viết thêm · {missing.map(([, name]) => name).join(", ")}</p>
      )}
      {desk.dirty && (
        <p>
          Lưu nháp để tạo bản xem trước mới. Quyền chia sẻ chỉ áp dụng cho tệp
          bạn chọn lần này.
        </p>
      )}
      {saved && !desk.dirty && !unsafe && !missing.length && (
        <ExportPage key={saved.revision} version={saved} />
      )}
    </section>
  );
}

function ExportPage({ version }: { version: WorkVersion }) {
  const v = answers(version.data);
  const tracks = pair(v, true).map((s) =>
    version.data.waves.find((w) => w.slot === s),
  );
  const [audio, include] = useState(false);
  const [clips, update] = useState<(ArrayBuffer | undefined)[]>([]);
  const [rights, permit] = useState([false, false]);
  const [busy, wait] = useState(false);
  const [error, fail] = useState("");
  const ready = audio && rights.every(Boolean) && !!clips[0] && !!clips[1];
  const text = pageHTML(version, false),
    html = ready ? pageHTML(version, true) : text;
  const [preview, show] = useState(text);
  useEffect(() => {
    if (!ready) {
      show(text);
      return;
    }
    const urls = clips.map((bytes) =>
      URL.createObjectURL(new Blob([bytes!], { type: "audio/wav" })),
    );
    show(
      html
        .replace('src="./before.wav"', 'src="' + urls[0] + '"')
        .replace('src="./after.wav"', 'src="' + urls[1] + '"'),
    );
    return () => urls.forEach((url) => URL.revokeObjectURL(url));
  }, [html, text, ready, clips]);
  async function attach(i: number, file: File, wave: WaveProof) {
    wait(true);
    fail("");
    permit(rights.map((b, j) => (i === j ? false : b)));
    const next = [...clips];
    next[i] = undefined;
    update(next);
    try {
      const clean = await cleanWave(file, wave);
      const result = [...next];
      result[i] = clean;
      update(result);
    } catch (e) {
      fail(
        e instanceof Error && !(e instanceof DOMException)
          ? e.message
          : "Không thể loại metadata an toàn. Dùng bản văn bản.",
      );
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <h3>
        Xem trước bản {version.revision} ·{" "}
        {ready ? "kèm hai bản nghe" : "chỉ văn bản"}
      </h3>
      <iframe
        title="Xem trước trang giới thiệu"
        sandbox="allow-same-origin"
        srcDoc={preview}
        className="preview17"
      />
      <button
        onClick={() =>
          saveBlob(
            new Blob([text], { type: "text/html;charset=utf-8" }),
            "gioi-thieu.html",
          )
        }
      >
        Xuất HTML văn bản
      </button>
      {v.refC && tracks.every(Boolean) ? (
        <fieldset disabled={busy}>
          <label>
            <input
              type="checkbox"
              checked={audio}
              onChange={(e) => {
                include(e.target.checked);
                permit([false, false]);
                update([]);
                fail("");
              }}
            />{" "}
            Kèm âm thanh trong ZIP riêng
          </label>
          {audio && (
            <>
              <p>
                Chọn lại chính xác hai WAV. Tạo bản PCM 24 bit không sao chép
                metadata. Giọng nói và nội dung trong tín hiệu vẫn có thể nhận
                diện người thật. Tự nghe lại trước khi chia sẻ.
              </p>
              <div className="workFields">
                {tracks.map(
                  (wave, i) =>
                    wave && (
                      <div key={wave.slot}>
                        <label className="pick17">
                          Gắn lại WAV {wave.slot}
                          <span aria-hidden="true">
                            {clips[i] ? "Đã khớp" : "Chọn tệp"}
                          </span>
                          <input
                            aria-label={"Gắn lại WAV " + wave.slot}
                            type="file"
                            accept=".wav"
                            onChange={(e) => {
                              const f = e.target.files?.[0];
                              e.target.value = "";
                              if (f) void attach(i, f, wave);
                            }}
                          />
                        </label>
                        <label>
                          <input
                            type="checkbox"
                            disabled={!clips[i]}
                            checked={rights[i]}
                            onChange={(e) =>
                              permit(
                                rights.map((b, j) =>
                                  j === i ? e.target.checked : b,
                                ),
                              )
                            }
                          />{" "}
                          Tôi có quyền chia sẻ bản {wave.slot}
                        </label>
                      </div>
                    ),
                )}
              </div>
              {busy && <p>Đang kiểm tra và tạo bản sạch trên máy…</p>}
              {error && <p role="alert">{error}</p>}
              {!ready && (
                <p>
                  Chưa đủ hai bản khớp và quyền riêng từng tệp. Có thể xuất HTML
                  văn bản.
                </p>
              )}
              <button
                disabled={!ready}
                onClick={() => {
                  if (ready)
                    saveBlob(bundle(html, clips[0]!, clips[1]!), "du-an.zip");
                }}
              >
                Xuất ZIP cục bộ
              </button>
            </>
          )}
        </fieldset>
      ) : (
        <p>
          Chưa có liên kết A/B và C còn hiệu lực để kèm âm thanh. Chỉ xuất văn
          bản.
        </p>
      )}
    </>
  );
}
