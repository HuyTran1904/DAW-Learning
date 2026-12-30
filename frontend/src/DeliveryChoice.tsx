import { bind, choices, another, diverges, finalLabel } from "./handoff";
import { answers, withFields, type Desk } from "./work16";
import { packGaps } from "./singer16";
import { Fields } from "./WorkParts";

export function DeliveryChoice({ desk }: { desk: Desk }) {
  const { data, log, change } = desk;
  if (!log) return null;
  const v = answers(data),
    items = choices(log, data);
  const gaps = packGaps(v, data.waves).filter(
    (x) => !x.startsWith("tự kiểm lại"),
  );
  return (
    <div className="delivery-choice">
      <h3>Chốt bản giao</h3>
      <p>
        {finalLabel(v)} {v.finalRevision && " · bản lưu " + v.finalRevision} ·
        Chưa có xác nhận của khách.
      </p>
      <label>
        Bản giao cuối
        <select
          aria-label="Bản giao cuối"
          disabled={desk.busy}
          value={v.finalSlot ?? ""}
          onChange={(e) =>
            change(
              bind(
                data,
                items.find((x) => x.slot === e.target.value),
              ),
            )
          }
        >
          <option value="">Chưa chốt</option>
          {items.map((item) => (
            <option key={item.slot} value={item.slot}>
              {item.slot} · bản{" "}
              {v.finalSlot === item.slot ? v.finalRevision : item.revision} ·{" "}
              {item.digest ? "có WAV" : "tự khai"}
            </option>
          ))}
        </select>
      </label>
      {!v.finalSlot && (
        <p>
          Lưu bản thử trước, rồi chọn A, B hoặc C. Bảng kê riêng chưa xác nhận
          bản giao.
        </p>
      )}
      {diverges(v) && (
        <Fields
          desk={desk}
          items={[["deliveryReason", "Vì sao giao khác quyết định sau sửa?"]]}
        />
      )}
      {v.finalSlot && (
        <div className="workBar">
          <button
            disabled={desk.busy || desk.reading || !!v.refPack || !!gaps.length}
            onClick={() =>
              change(
                withFields(data, { refPack: String(log.versions.length + 1) }),
              )
            }
          >
            {v.refPack
              ? "Đã tự kiểm gói " + v.finalSlot
              : "Tôi đã mở và tự kiểm gói " + v.finalSlot}
          </button>
          <button
            disabled={desk.busy || desk.dirty || desk.reading}
            onClick={() => change(another(data))}
          >
            Tạo vòng sửa từ {v.finalSlot}
          </button>
        </div>
      )}
    </div>
  );
}
