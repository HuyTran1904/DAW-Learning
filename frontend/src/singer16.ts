import { finalLabel, diverges } from "./handoff";
import { valid, inRange, durationError, oldEvidence } from "./evidence17";
import type { WaveProof, WorkData } from "./models";
import { answers, present, type Fields } from "./work16";
import type { FieldList } from "./WorkParts";

export const brief =
  "Một ca sĩ có đoạn hát mộc muốn nghe thử bản phối Pop/R&B dài 60–90 giây. Điệp khúc cần mở hơn nhưng vẫn nghe rõ lời cuối câu. Ca sĩ cần thêm bản không giọng để tập. Hai bên dự kiến một vòng sửa.";
export const feedback =
  "Giữ tempo, làm giọng gần hơn. Nếu hạ tông thì lịch giao thay đổi thế nào?";
export const roles = [
  "Phối khí",
  "Sản xuất và phối khí",
  "Thu và phối khí",
  "Chỉnh sửa bản phối",
];
export const options = ["Giữ A", "Giữ B", "Không phân biệt được"];
export const decisions = [
  "Giữ bản C",
  "Quay lại A",
  "Quay lại B",
  "Chưa quyết định",
];
export const tests = ["Mở được", "Lỗi khi mở", "Chưa thử"];
export const requestFields: FieldList = [
  ["role", "Vai trò của bạn", roles],
  ["purpose", "Ca sĩ sẽ dùng bản nghe thử để làm gì?"],
  ["question", "Câu hỏi cần làm rõ trước khi nhận việc"],
  [
    "material",
    "Tư liệu",
    ["Tự thu", "Giọng được phép dùng", "Bè chính thay thế"],
  ],
  ["source", "Nguồn và quyền sử dụng"],
  ["outputs", "Các bản cần giao"],
  [
    "stemPlan",
    "Có hẹn giao nhóm âm thanh riêng (stems)?",
    ["Có hẹn", "Không hẹn"],
  ],
  ["deadline", "Thời hạn dự kiến"],
  ["rounds", "Số vòng sửa"],
  ["approval", "Điều cần xác nhận trước khi bắt đầu"],
];
export const quoteFields: FieldList = [
  ["service", "Dịch vụ"],
  ["included", "Phần đã gồm"],
  ["outside", "Ngoài phạm vi"],
  ["quote", "Số tiền luyện báo giá"],
  ["currency", "Đơn vị tiền"],
  ["approveAt", "Mốc duyệt"],
  ["schedule", "Lịch giao"],
  ["over", "Xử lý sửa thêm"],
];
export const compareFields: FieldList = [
  ["region", "Mốc chung của A và B"],
  ["level", "Mức nghe", ["Đã cân mức", "Không cân được"]],
  ["wins", "Ưu điểm nghe được ở A và B"],
  ["cost", "Đánh đổi khi chọn hướng"],
  ["take", "Quyết định ban đầu", options],
];
export const responseFields: FieldList = [
  ["scope", "Có thể làm ngay trong vòng sửa"],
  ["ask", "Phải hỏi lại điều gì?"],
  ["extra", "Việc phát sinh và thời gian"],
  ["decision", "Quyết định về lịch và phạm vi"],
];
export const manifest: FieldList = [
  ["versionC", "Ký hiệu bản C"],
  ["changeC", "Một thay đổi so với bản đầu"],
  ["changed", "Mốc đã sửa (m:ss)"],
  ["resultC", "Kết quả nghe lại tại mốc sửa"],
  ["control", "Mốc khác (m:ss)"],
  ["side", "Tác dụng phụ nghe được hoặc chưa rõ"],
  ["after", "Quyết định sau sửa", decisions],
  ["why", "Vì sao giữ hoặc bỏ thay đổi?"],
  ["vocal", "Bản có giọng · ký hiệu"],
  ["vocalTest", "Mở thử bản có giọng", tests],
  ["instrumental", "Bản không giọng · ký hiệu"],
  ["instrumentalTest", "Mở thử bản không giọng", tests],
  ["credit", "Ghi công (credit) và giới hạn chia sẻ"],
  ["unknown", "Điều chưa kiểm"],
];
export const criteria = [
  "Đúng yêu cầu",
  "Bố cục",
  "Độ rõ lời",
  "Tác dụng của bản sửa",
  "Khả năng mở gói giao",
];
export const hasTake = (data: WorkData) =>
  present(answers(data), ...compareFields.map(([k]) => k));
export const realVoice = (v: Fields) =>
  ["Tự thu", "Giọng được phép dùng"].includes(v.material);
export function missingDelivery(v: Fields, waves: WaveProof[] = []) {
  const gaps = packGaps(v, waves);
  if (v.finalSlot || v.refPack) return gaps;
  return [...gaps, ...comparisonGaps(v, waves)];
}
export function comparisonGaps(v: Fields, waves: WaveProof[]) {
  const gaps: string[] = [];
  if (!present(v, "versionC", "changeC", "resultC", "side", "after", "why"))
    gaps.push("lưu bản C, quyết định và kết quả nghe lại");
  if (waves.some(durationError)) gaps.push("thời lượng ngoài đề 60–90 giây");

  if (v.after && v.after !== "Giữ bản C")
    gaps.push("chốt lại bản giao sau quyết định bỏ hoặc hoãn C");
  if (v.refC && v.refPack !== v.refC)
    gaps.push("tự kiểm lại gói giao đúng bản C");
  if (waves.length && !v.refC) gaps.push("kiểm lại kết luận C và gói giao");
  if (!inRange(v, waves, true, "brief"))
    gaps.push("kiểm hai mốc khác nhau theo m:ss");
  return gaps;
}
export function packGaps(v: Fields, waves: WaveProof[]) {
  const gaps: string[] = [];
  if (v.finalSlot) {
    if (!v.refPack) gaps.push("tự kiểm lại gói giao theo " + v.finalSlot);
    if (diverges(v) && !v.deliveryReason?.trim())
      gaps.push("giải thích lựa chọn khác quyết định sau sửa");
    const source = waves.find((w) => w.slot === v.finalSlot);
    if (source && (durationError(source) || !source.peak))
      gaps.push("kiểm thời lượng và tín hiệu bản giao");
  }
  if (v.vocalFile && v.vocalFile === v.instrumentalFile)
    gaps.push("trùng nội dung hai tệp giao");
  if (!realVoice(v)) gaps.push("có giọng thật để kiểm lời");
  if (!present(v, "vocal") || v.vocalTest !== "Mở được")
    gaps.push("xuất và mở lại bản có giọng");
  if (!present(v, "instrumental") || v.instrumentalTest !== "Mở được")
    gaps.push("xuất và mở lại bản không giọng");
  if (
    v.vocal?.trim() &&
    v.vocal.trim().toLowerCase() === v.instrumental?.trim().toLowerCase()
  )
    gaps.push("phân biệt hai bản giao");
  if (!v.stemPlan) gaps.push("xác nhận có hẹn stems hay không");
  if (
    v.stemPlan === "Có hẹn" &&
    (!present(v, "stems") || v.stemTest !== "Mở được")
  )
    gaps.push("ghi và mở lại stems đã hẹn");
  if (!present(v, "source", "credit")) gaps.push("kiểm nguồn và ghi công");
  return gaps;
}

export function blankSheet(n: number) {
  return [
    "# Phiếu nghe độc lập " + n + " · Mô phỏng",
    "Mã dự án ____ · Bản số ____ · Ngày ____",
    "Nghe cùng vùng ở mức tương đương trước khi trao đổi. A / B / Không phân biệt được / Chưa thử ____",
    "0 chưa đạt · 1 đạt một phần · 2 đạt · ? chưa đủ dữ liệu. Thiếu giọng thật thì để ? ở độ rõ lời.",
    "| Tiêu chí | 0 / 1 / 2 / ? | Mốc | Ghi chú và cách kiểm lại |",
    "|---|---|---|---|",
    ...criteria.map((s) => "| " + s + " | | | |"),
  ].join("\n");
}

// Export only fixed choices and timecodes. Never copy a learner's free text or file identifiers.
export function outline(data: WorkData, revision: number, unlocked: boolean) {
  const v = answers(data),
    gaps = missingDelivery(v, data.waves);
  const pick = (key: string, list: string[]) =>
    list.includes(v[key]) ? v[key] : "Chưa chọn";
  const stamp = (s: string) => (valid(s, 90) ? s : "Chưa ghi");
  return [
    "# Phối cho ca sĩ · Mô phỏng · bản lưu " + revision,
    brief,
    oldEvidence(data)
      ? "Ghi chú tham khảo · cần nghe lại trước khi dùng kết luận."
      : v.refC
        ? "Nhận xét gắn với tệp tại bản " + v.refC + " · học viên tự ghi."
        : "Ghi chép tự khai · chưa đối chiếu với tệp.",
    v.versionC ? "Bản thử sau sửa · C" : "Chưa ghi bản thử sau sửa",
    finalLabel(v),
    "Vai trò · " + pick("role", roles),
    "Mốc sửa · " + stamp(v.changed) + " / Mốc đối chiếu · " + stamp(v.control),
    "Trước · " + pick("take", options) + " / Sau · " + pick("after", decisions),
    "Phản hồi mô phỏng · " + (unlocked ? feedback : "Chưa mở"),
    "Bàn giao tự kiểm · " +
      (gaps.length ? "Còn thiếu · " + gaps.join(", ") : "Đủ bảng kê tự khai"),
    "Chưa kiểm độc lập · " +
      (!realVoice(v) ? "độ rõ lời, " : "") +
      "quyền nguồn, tệp giao và sự chấp nhận của người nghe.",
    "Không có xác nhận từ khách hoặc giao dịch trong bài mô phỏng.",
  ].join("\n\n");
}

// Labels for read-only historical versions, including both independent sheets.
const labels: Record<string, string> = Object.fromEntries(
  [
    ...requestFields,
    ...quoteFields,
    ...compareFields,
    ...responseFields,
    ...manifest,
  ].map(([key, label]) => [key, label]),
);
Object.assign(labels, {
  finalSlot: "Bản giao",
  finalRevision: "Bản lưu được chọn",
  deliveryReason: "Lý do chốt",
  roundBase: "Bản gốc vòng mới",
  refPack: "Tự kiểm gói giao tại bản",
  coachAim: "Mục tiêu nghe",
  coachAccess: "Tư liệu",
  coachControl: "Đối chứng A/B",
  coachNotes: "Cặp nốt tự ghi",
  coachLevel: "Mức hỗ trợ",
  coachChange: "Thay đổi đã thử",
  coachReason: "Căn cứ và tác dụng phụ",
  coachDecision: "Xử lý bản thử",
  coachHeard: "Điều nghe thấy",
  coachResult: "Kết quả tự nghe",
  coachGuess: "Giả thuyết",
  coachRef: "Lưu kết quả tại bản",
  coachClient: "Nháp riêng cho khách",
  coachRequest: "Cách xử lý yêu cầu phát sinh",
  lengthAB: "Vùng A/B (giây)",
  lengthC: "Vùng so C (giây)",
  refAB: "Nhận xét A/B tại bản",
  refC: "Nhận xét C tại bản",
  offsetB: "Mốc riêng B",
  offsetC: "Mốc riêng C",
  offsetControl: "Đối chứng riêng C",
  tradeoff: "Tác dụng phụ",
  blindNote: "Lượt ẩn tên",
  vocalFile: "Tệp có giọng",
  instrumentalFile: "Tệp tập",
  cue: "Mốc phát chung",
  legacy: "Liên kết Portfolio",
  map: "Bố cục",
  contrast: "Tương phản",
  first: "Bản đầu",
  marker: "Mốc nghe",
  source: "Nguồn",
  feedback: "Phản hồi",
  hypothesis: "Giả thuyết",
  change: "Một thay đổi",
  choice: "Lựa chọn",
  why: "Lý do",
  stems: "Nhóm âm thanh",
  stemTest: "Kiểm nhóm âm thanh",
  sent: "Gửi đề xuất",
  accepted: "Chấp nhận đề xuất",
  delivered: "Giao bài",
  approved: "Nghiệm thu",
  paid: "Nhận tiền",
  returned: "Khách quay lại",
  deliveredVersion: "Bản giao",
});
export function answerLabel(key: string) {
  const match = key.match(/^r([12])_(target|ab|([0-4])(score|marker|note))$/);
  if (!match) return Object.hasOwn(labels, key) ? labels[key] : "Ghi chú";
  const [, number, field, axis, type] = match;
  const part =
    type === "score" ? "Điểm" : type === "marker" ? "Mốc" : "Ghi chú";
  return (
    "Phiếu " +
    number +
    " · " +
    (field === "target"
      ? "Bản được nghe"
      : field === "ab"
        ? "So A/B"
        : criteria[Number(axis)] + " · " + part)
  );
}
