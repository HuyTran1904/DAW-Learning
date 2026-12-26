import { useLayoutEffect, useRef, useState } from "react";

type Props = {
  busy: boolean;
  stay: () => void;
  leave: () => void;
  save: () => Promise<boolean>;
};

export function UnsavedChangesDialog({ busy, stay, leave, save }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const mounted = useRef(false);
  const [failed, setFailed] = useState(false);
  useLayoutEffect(() => {
    const dialog = ref.current!;
    const origin = document.activeElement;
    mounted.current = true;
    dialog.showModal();
    dialog.querySelector("button")?.focus();
    return () => {
      mounted.current = false;
      dialog.close();
      if (origin instanceof HTMLElement && origin.isConnected) origin.focus();
    };
  }, []);
  return (
    <dialog
      className="leave-study"
      ref={ref}
      aria-labelledby="leave-title"
      aria-describedby="leave-notice"
      onCancel={(event) => {
        event.preventDefault();
        stay();
      }}
    >
      <h2 id="leave-title">Có thay đổi chưa lưu.</h2>
      <p id="leave-notice">
        Bạn muốn giữ bản nháp trên máy trước khi rời bài này?
      </p>
      {failed && (
        <p role="alert">
          Chưa lưu được. Kiểm tra kết nối hoặc sổ đang mở ở tab khác. Bản sửa
          vẫn còn tại đây.
        </p>
      )}
      <div>
        <button onClick={stay}>Ở lại</button>
        <button
          className="cta"
          disabled={busy}
          onClick={async () => {
            setFailed(false);
            const ok = await save();
            if (!mounted.current) return;
            if (ok) leave();
            else setFailed(true);
          }}
        >
          Lưu và rời đi
        </button>
        <button disabled={busy} onClick={leave}>
          Bỏ thay đổi
        </button>
      </div>
    </dialog>
  );
}
