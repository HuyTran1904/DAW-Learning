import type { WorkData, WorkLog } from "./models";
import { answers, type Kind } from "./work16";
import { inRange, valid, qualifies } from "./evidence17";
import { reviewAt } from "./studyReview";
export const transfer = {
  beat: [
    "Đổi tiếng vỗ ở phách khác rồi nghe ẩn tên. Gõ tay qua ô cuối trước khi xem đáp án.",
    "Tạo một khoảng nghỉ để dẫn về đầu vòng. Giữ trống trầm, tự giải thích chỗ đặt tiếng vỗ.",
  ],
  demo: [
    "Dùng vòng khác. Bỏ lớp đệm ở nửa câu trước điệp khúc và kiểm nhịp đi vào câu.",
    "Giữ lớp đệm, thay khoảng trống của bè đáp. Kiểm xem phần mở có bị hụt khi nghe từ đầu.",
  ],
  brief: [
    "Đổi ca sĩ hoặc bè thay thế. Giữ đuôi vang, thử rút nốt đệm che cuối câu. Kiểm lại một câu khác.",
    "Nhận đề mới cần điệp khúc gần hơn nhưng câu sau vẫn sâu. Tự chọn một biến, xuất hai phương án và giải thích khi nào nên bỏ bản sửa.",
  ],
};
export function moved(data: WorkData) {
  return data.pads.flatMap((x, i) => (x !== i % 2 ? [i + 1] : [])).join(", ");
}
export function completed(data: WorkData, kind: Kind) {
  const v = answers(data);
  if (kind === "beat")
    return (
      !!moved(data) &&
      !!v.blindNote?.startsWith("Ô 4 · phách " + moved(data) + " ·")
    );
  if (kind === "demo")
    return (
      qualifies(data, kind, false) &&
      !!v.first?.trim() &&
      (!data.waves.length || !!v.refAB)
    );
  if (kind === "brief")
    return (
      qualifies(data, kind, false) &&
      qualifies(data, kind, true) &&
      !!v.scope?.trim() &&
      (!data.waves.length || !!v.refC)
    );
  return false;
}
export function nextAction(data: WorkData, kind: Kind) {
  const v = answers(data);
  if (kind === "beat")
    return !moved(data)
      ? "Đổi một phách ở ô cuối."
      : completed(data, kind)
        ? transfer.beat[0]
        : "Nghe ẩn tên và mô tả tiếng vỗ đã đổi ở ô cuối.";
  if (kind === "free" || kind === "paid")
    return "Đối chiếu ngày với lịch giao, chỉ ghi các mốc đã diễn ra.";
  if (kind === "demo" && !v.first)
    return "Lưu bản A và mốc chuyển đoạn ở bước Kết bài.";
  if (!qualifies(data, kind, false))
    return (
      "Ghi mốc A/B, điều nghe được và cái giá của lựa chọn ở bước " +
      (kind === "demo" ? "Sửa và chọn." : "Chọn hướng.")
    );
  if (data.waves.length && !v.refAB)
    return "Nghe lại A/B trên cùng câu và gắn nhận xét trước khi dùng kết luận.";
  if (kind === "demo") return transfer.demo[0];
  if (!v.scope?.trim())
    return "Ở bước Phản hồi, chốt một thay đổi vừa phạm vi.";
  if (!inRange(v, data.waves, true, kind))
    return "Ghi mốc sửa và một mốc đối chứng khác trong cả hai bản.";
  if (!completed(data, kind))
    return valid(v.control, 90)
      ? "Mở lại " +
          v.control +
          " và kiểm xem câu sau có bị khô hơn. Ghi lý do giữ hoặc bỏ C."
      : "Ghi kết quả nghe và lý do giữ hoặc bỏ C.";
  return "Đã ghi căn cứ cho vòng sửa. Kiểm riêng gói giao và viết trang giới thiệu.";
}
export function repeats(log: WorkLog) {
  const kind = log.key.kind;
  if (kind === "free" || kind === "paid") return [];
  const first = log.versions.find((r) => completed(r.data, kind));
  const practice = log.practice;
  const saved = [first?.saved, practice?.first].filter(Boolean).sort()[0];
  if (!saved) return [];
  const tasks =
    practice?.first && !practice.hidden
      ? [practice.transfer, practice.review]
      : transfer[kind];
  return tasks.map((task, i) => {
    const at = reviewAt(Date.parse(saved), !!i);
    return { task, at, label: i ? "7 ngày" : "48 giờ" };
  });
}
