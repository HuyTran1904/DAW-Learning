import { drum, kits, padNames } from "./drums10";
import { voice, keyboards, basses } from "./voices10";
import { inspectPcm, PcmCache } from "./pcm10";
import type { Clip } from "./comparison10";

type Tone = "piano" | "bass" | "808" | "pad";
type Hit = {
  at: number;
  length: number;
  note: number;
  velocity: number;
  tone: Tone;
};
export type Contrast = {
  ask: string;
  reason: string;
  a: Hit[];
  b: Hit[];
  preserve: boolean;
  beats: number;
};
function pair(
  ask: string,
  reason: string,
  a: Hit[],
  b: Hit[],
  preserve = false,
  beats = 8,
): Contrast {
  return { ask, reason, a, b, preserve, beats };
}
// All positions and durations use quarter notes at 120 BPM. Pad notes are local pad indices.
function notes(
  at: number,
  length: number,
  pitches: number[],
  velocity = 80,
  tone: Tone = "piano",
): Hit[] {
  return pitches.map((note) => ({ at, length, note, velocity, tone }));
}
function bottom(at: number, length: number, pitch: number, sub = false) {
  return notes(at, length, [pitch], 88, sub ? "808" : "bass");
}
function percussion(note: number, positions: number[], velocity = 84) {
  return positions.map((at) => ({
    at,
    length: 0.5,
    note,
    velocity,
    tone: "pad" as const,
  }));
}
const beats = [0, 1, 2, 3, 4, 5, 6, 7];
const kick = (...at: number[]) => percussion(0, at);
const rim = (...at: number[]) => percussion(7, at);
const hats = (...at: number[]) => percussion(3, at, 64);
const count = percussion(3, beats, 44);
const back = percussion(1, [1, 3, 5, 7]);
const pulse = kick(0, 2, 4, 6);
const ticks = [...count, ...pulse];
const c = [48, 55, 64],
  f = [41, 57, 60],
  g = [43, 55, 59, 62],
  v7 = [43, 53, 59, 62];
function blocks(...stacks: number[][]) {
  const duration = 8 / stacks.length;
  return stacks.flatMap((pitches, i) => notes(i * duration, duration, pitches));
}
function line(...pitches: number[]) {
  return pitches.flatMap((p, i) => notes(i, 0.9, [p]));
}
const reply = notes(4, 1, [64, 67]);

const padUnder = notes(0, 4, [52, 55]);
const bassChange = bottom(4, 2, 38, true);
const start808 = bottom(0, 1, 36, true);
const cells = [0, 0.5, 1.5, 2];
const threes = beats.flatMap((i) => [i, i + 1 / 3, i + 2 / 3]);
const eighths = beats.flatMap((i) => [i, i + 0.5]);

export const contrasts: Record<string, Contrast> = {
  "F01.04": pair(
    "Gõ đều tám phách. Một tiếng biến mất ở đâu?",
    "B bỏ kick thứ ba. Hat vẫn đánh cả tám phách nên cú sau không phải đến sớm.",
    [...count, ...kick(...beats)],
    [...count, ...kick(0, 1, 3, 4, 5, 6, 7)],
  ),
  "F01.05": pair(
    "Tiếp tục đếm khi trống im. Lượt thứ hai vào đúng số một ở bản nào?",
    "A đợi đủ bốn phách. B bắt đầu nhóm thứ hai sớm nửa phách dù tiếng cuối nhóm trước đã tắt.",
    kick(0, 1, 2, 4, 5, 6),
    kick(0, 1, 2, 3.5, 4.5, 5.5),
  ),
  "F01.07": pair(
    "So tiếng gõ và hat ở đầu, giữa, cuối. Khe hở có lớn dần?",
    "A trễ đều 40 ms. B bắt đầu cùng độ trễ nhưng cộng 15 ms sau mỗi phách. Dịch cả nhóm không sửa được độ trôi.",
    [...count, ...rim(...beats.map((i) => i + 0.08))],
    [...count, ...rim(...beats.map((i) => i + 0.08 + 0.03 * i))],
  ),
  "F01.08": pair(
    "Đếm qua hai ô. Đâu là cú cuối bị hụt ngay trước ô thứ hai?",
    "A có cú lấy đà trước ô hai. B thiếu cú đó dù kick đầu ô hai còn nguyên.",
    [...ticks, ...rim(1.5, 3.5, 5.5, 7.5)],
    [...ticks, ...rim(1.5, 5.5, 7.5)],
  ),
  "F01.09": pair(
    "Gõ cùng rim ở phách sáu. Có cần kéo cả nhóm để sửa?",
    "A chỉ trễ ở phách sáu 90 ms. B đưa đúng cú ấy về hat. Nghe lại rồi tự chơi hai lượt để kiểm tay.",
    [...count, ...rim(1, 3, 5.18, 7)],
    [...count, ...rim(1, 3, 5, 7)],
  ),
  "F01.10": pair(
    "Đếm qua hai giây đầu, kể cả khi im. Dấu nào báo trước cú kick?",
    "B thêm hai rim cách nhau đúng một phách trước kick. Thử vào cùng kick rồi bỏ hai tiếng dẫn.",
    [...kick(4, 6), ...percussion(1, [5, 7])],
    [...rim(2, 3), ...kick(4, 6), ...percussion(1, [5, 7])],
  ),
  "F02.05": pair(
    "Sau nền Sol, ngân một nốt bạn muốn dừng lại. Nốt cuối nào gần ý bạn?",
    "Giữ nền Đô ở nửa sau. A kết trên Đô, B trên Rê. Cảm giác muốn đi tiếp còn tùy câu trước.",
    [...blocks(g, c), ...notes(4, 3, [72])],
    [...blocks(g, c), ...notes(4, 3, [74])],
  ),
  "F02.07": pair(
    "Đặt tai vào nốt giữa hai vỏ Đô và Sol. Lượt nào đổi màu?",
    "Ở lần đánh thứ hai B hạ Mi thành Mi giáng. Đô và Sol giữ nguyên. Thử ngân riêng bậc ba.",
    blocks([60, 64, 67], [60, 64, 67]),
    blocks([60, 64, 67], [60, 63, 67]),
  ),
  "F02.09": pair(
    "Nghe Fa thăng đi lên Sol trên nền Đô. Nó lướt qua hay đứng lại?",
    "B rút Fa thăng từ hai phách xuống nửa phách. Giờ vào Sol giữ nguyên. Thử đổi riêng trường độ trước khi đổi cao độ.",
    [...blocks(c), ...notes(2, 2, [66]), ...notes(4, 2, [67])],
    [...blocks(c), ...notes(2, 0.5, [66]), ...notes(4, 2, [67])],
  ),
  "F02.10": pair(
    "Ngân nốt cuối trong khoảng lặng. Cảm giác về Đô còn rõ khi tiếng kéo dài không?",
    "B giữ Đô cuối thêm hai phách. Cùng cao độ, thời gian dành cho khoảng im khác nhau.",
    [...blocks(g, []), ...notes(4, 1, [60])],
    [...blocks(g, []), ...notes(4, 3, [60])],
  ),
  "F03.01": pair(
    "Hai nốt ngoài đứng yên. Thêm nốt nào vào giữa Rê và La để được hợp âm thứ?",
    "Ở nửa sau A thêm Fa thăng, B thêm Fa. Thử chỉ dịch phím giữa một bán âm trên Piano roll.",
    blocks([62, 69], [62, 66, 69]),
    blocks([62, 69], [62, 65, 69]),
  ),
  "F03.02": pair(
    "Ở lần đánh thứ hai, nốt thấp nhất còn là Đô không?",
    "B đưa Đô 60 lên 72. Mi thành đáy của hợp âm Đô trưởng đảo một, gốc vẫn là Đô.",
    blocks([60, 64, 67], [60, 64, 67]),
    blocks([60, 64, 67], [64, 67, 72]),
  ),
  "F03.03": pair(
    "Ngân Đô khi chuyển từ Đô trưởng sang Fa trưởng. Bè Đô nào đứng yên?",
    "A đánh lại Đô 60 cùng chỗ, B chuyển nó lên 72. Chung tên nốt vẫn có thể nhảy quãng tám.",
    blocks([48, 55, 60, 64], [53, 57, 60]),
    blocks([48, 55, 60, 64], [53, 57, 72]),
  ),
  "F03.04": pair(
    "Chỉ lần theo bass vào hợp âm cuối. Nền nào tiến một bước từ Fa?",
    "A đi Fa xuống Đô, B đi Fa xuống Mi dưới cùng các nốt Đô trưởng. Kiểm lại cảm giác dừng khi tắt bass.",
    [...blocks(f, []), ...reply, ...bottom(4, 3, 36), ...notes(4, 1, [60])],
    [...blocks(f, []), ...reply, ...bottom(4, 3, 40), ...notes(4, 1, [60])],
  ),
  "F03.06": pair(
    "Gõ lại tiết tấu bốn tiếng khi rim chuyển thành hat. Bản nào giữ được dấu gõ?",
    "A nhắc lại đúng khoảng cách ở ô sau. B dời cú thứ ba lên trước nửa phách.",
    [...rim(...cells), ...hats(4, 4.5, 5.5, 6)],
    [...rim(...cells), ...hats(4, 4.5, 5, 6)],
  ),
  "F03.07": pair(
    "Hít một hơi ngắn trước vế đáp. Đoạn nào chừa chỗ?",
    "A giữ tiếng đến sát vế đáp. B rút đuôi một phách. Kiểm lại cả đuôi vang trong dự án.",
    [...notes(2, 2, [62]), ...reply],
    [...notes(2, 1, [62]), ...reply],
  ),
  "F03.08": pair(
    "Ngân Sol qua lần đổi nền. Bản nào khiến bạn muốn nối tiếp?",
    "A về Đô, B ở Sol trưởng. Bè cao Sol giữ nguyên. Chọn kết theo ý định của câu.",
    [...blocks(g, c), ...notes(4, 3, [67])],
    [...blocks(g, g), ...notes(4, 3, [67])],
  ),
  "F03.09": pair(
    "Tìm cú nhảy của bè trên khi hợp âm đổi. Đầu nốt có lệch thời gian không?",
    "B hạ Sol cuối một quãng tám để nối từ La gần hơn. Hai khối vẫn vào ở đúng mốc cũ.",
    blocks([53, 60, 69], [48, 64, 79]),
    blocks([53, 60, 69], [48, 64, 67]),
  ),
  "F04.01": pair(
    "Nốt thứ hai đến sớm hơn hay khoảng chờ dài hơn?",
    "B rút riêng cạnh phải nốt đầu. Cạnh trái của nốt sau vẫn ở phách ba.",
    [...notes(0, 2, [60]), ...notes(2, 1, [64])],
    [...notes(0, 0.5, [60]), ...notes(2, 1, [64])],
  ),
  "F04.03": pair(
    "Đếm bốn phần bằng nhau mỗi phách. Cú phụ ở phần thứ hai hay thứ ba?",
    "A cách đầu phách 1/4 phách, B cách 1/2. Chọn Snap phù hợp rồi kéo riêng cú phụ.",
    [...pulse, ...rim(0.25, 2.25, 4.25, 6.25)],
    [...pulse, ...rim(0.5, 2.5, 4.5, 6.5)],
  ),
  "F04.09": pair(
    "Tại giây thứ hai có một hay hai cú rim?",
    "A có thêm cú trước đường nối 45 ms. B chỉ bỏ cú ở ô trước, vẫn giữ cú đầu ô sau.",
    [...pulse, ...rim(0, 3.91, 4)],
    [...pulse, ...rim(0, 4)],
  ),
  "P02.02": pair(
    "Gõ theo snare chính. Tắt cú ma có làm đổi điểm bạn muốn nhấn?",
    "B thêm snare lực 24 ngay trước hai cú chính. Lực của nhấn chính giữ nguyên.",
    [...pulse, ...back],
    [...pulse, ...back, ...percussion(1, [2.75, 6.75], 24)],
    true,
  ),
  "P02.04": pair(
    "Gõ theo kick và đếm hat giữa hai kick. Tốc độ nền có đổi?",
    "Mỗi phách A chia đôi, B chia ba. Cả hai cùng có kick trên đầu phách.",
    [...kick(...beats), ...hats(...eighths)],
    [...kick(...beats), ...hats(...threes)],
  ),
  "P02.08": pair(
    "Cú kick mở ô hai nổi rõ hơn khi có hay khi thiếu cú chốt fill?",
    "B bỏ tom cuối cách đích 1/4 phách. Thử thêm lại mà không tăng kick.",
    [...pulse, ...percussion(10, [3, 3.25, 3.5, 3.75])],
    [...pulse, ...percussion(10, [3, 3.25, 3.5])],
    true,
  ),
  "P02.09": pair(
    "Nghe cú kick vào ô hai so với hat. Lỗi cục bộ hay cả ô bị trượt?",
    "A để kick đầu ô sau đến muộn 80 ms. B sửa riêng thời điểm phát. Tự kiểm khoảng im đầu mẫu trước khi kéo nốt.",
    [...count, ...kick(0, 2, 4.16, 6)],
    [...count, ...pulse],
  ),
  "P03.03": pair(
    "Nghe chỗ nhường cho snare. Bản nào để bass ngân tới sát cú đánh?",
    "A giữ bass một phách, B giữ nửa phách. So khoảng nghỉ trên cùng nhịp trống.",
    [...back, ...[0, 2, 4, 6].flatMap((t) => bottom(t, 1, 40))],
    [...back, ...[0, 2, 4, 6].flatMap((t) => bottom(t, 0.5, 40))],
  ),
  "P03.06": pair(
    "Khi Rê vào, đuôi Đô còn rung cùng nó không?",
    "A kéo Đô qua Rê một phách. B dừng Đô ở ngay đầu Rê. Thử thêm chế độ ngắt nốt trước trong nhạc cụ của bạn.",
    [...start808, ...bottom(2, 3, 36, true), ...bassChange],
    [...start808, ...bottom(2, 2, 36, true), ...bassChange],
  ),
  "P03.08": pair(
    "Ở phách cuối trước Fa, bass đứng tại Đô hay bước lên Mi?",
    "B dùng Mi tiến nửa cung tới Fa. So với A lặp Đô ở đúng thời điểm ấy.",
    [...blocks(c, f), ...bottom(3, 1, 36), ...bottom(4, 3, 41)],
    [...blocks(c, f), ...bottom(3, 1, 40), ...bottom(4, 3, 41)],
  ),
  "P03.09": pair(
    "Nốt thứ mấy phình lên? Đổi vị trí nghe rồi kiểm lại.",
    "B cố ý tăng lực nốt thứ ba từ 88 lên 116. Nếu cả A cũng phình tại một chỗ ngồi, kiểm thêm tai nghe.",
    beats.filter((t) => t % 2 === 0).flatMap((t) => bottom(t, 1.8, 38)),
    [
      ...bottom(0, 1.8, 38),
      ...bottom(2, 1.8, 38),
      ...notes(4, 1.8, [38], 116, "bass"),
      ...bottom(6, 1.8, 38),
    ],
    true,
  ),
  "P04.01": pair(
    "Gõ tiếp bốn tiếng cùng nhịp khi chuyển từ phím sang rim. Mốc nào khác?",
    "B đẩy cú thứ hai của phần gõ muộn nửa phách. A giữ nguyên khoảng cách của bốn phím.",
    [...cells.flatMap((t) => notes(t, 0.45, [60])), ...rim(4, 4.5, 5.5, 6)],
    [...cells.flatMap((t) => notes(t, 0.45, [60])), ...rim(4, 5, 5.5, 6)],
  ),
  "P04.02": pair(
    "Điểm cao nhất có còn hút tai khi bớt thời gian ngân?",
    "B giảm độ dài Đô trên từ hai phách còn một. Dừng giữa hai lượt và chỉ lại đỉnh trên lưới.",
    [...line(60, 67), ...notes(2, 2, [72]), ...reply],
    [...line(60, 67), ...notes(2, 1, [72]), ...reply],
  ),
  "P04.03": pair(
    "Khi không nhìn phím, dấu nào cho biết bè đáp đã vào?",
    "A đáp cùng âm vực, B đáp thấp hơn một quãng tám. So độ tách của hai vai trước khi chọn âm sắc.",
    [...line(60, 64), ...notes(4, 1, [64]), ...notes(5, 1, [60])],
    [...line(60, 64), ...notes(4, 1, [52]), ...notes(5, 1, [48])],
  ),
  "P04.04": pair(
    "Thử lấy hơi trước mốc 2 giây. Có cú lấy đà nào chiếm chỗ không?",
    "B thêm nốt ngay trước câu sau. Phím chỉ đánh dấu nhịp. Cần hát thử để biết thời gian lấy hơi thực tế.",
    [...notes(0, 3, [65]), ...reply],
    [...notes(0, 3, [65]), ...notes(3.5, 0.5, [67]), ...reply],
  ),
  "P04.08": pair(
    "Sau lần nhắc, dấu lấy đà hay điểm đáp đã thay đổi?",
    "B giữ nhịp và hai nốt đầu của lần nhắc, đổi nốt đáp lên một cung. Thử hát lại khi tắt tiếng đàn.",
    [
      ...line(60, 62, 64),
      ...notes(4, 0.9, [60]),
      ...notes(5, 0.9, [62]),
      ...notes(6, 0.9, [64]),
    ],
    [
      ...line(60, 62, 64),
      ...notes(4, 0.9, [60]),
      ...notes(5, 0.9, [62]),
      ...notes(6, 0.9, [66]),
    ],
  ),
  "P06.02": pair(
    "Gõ nhịp điểm mở của đoạn sau. Bạn đã nghe gợi ý đó ở đầu chưa?",
    "B đưa riêng hai tiếng rim của ô sau lên mở bài. Thử bỏ chúng rồi tự gõ dự đoán.",
    [...pulse, ...rim(4.5, 5.5)],
    [...pulse, ...rim(0.5, 1.5, 4.5, 5.5)],
  ),
  "P06.05": pair(
    "Khi vào ô hai, cú chuyển có ích hay lấn nhấn chính?",
    "B chen cụm tom dồn ở phách bốn trước tiếng clap. Thử tắt cụm này khi đã có lời dẫn.",
    [...ticks, ...percussion(2, [4])],
    [...ticks, ...percussion(2, [4]), ...percussion(10, [3, 3.5, 3.75])],
  ),
  "P06.08": pair(
    "Dừng lặp và nghe một lượt. Câu nào để lại đuôi sau cú chốt?",
    "A tắt hợp âm sau một phách. B chừa bốn phách cho phần ngân. Đo lại đuôi khi xuất WAV.",
    [...back.slice(0, 2), ...notes(4, 1, c)],
    [...back.slice(0, 2), ...notes(4, 4, c)],
  ),
  "I01.01": pair(
    "Sau hợp âm Đô, thử đoán điểm dừng khi nền đổi nhưng bass vẫn giữ Đô.",
    "A lặp Đô trưởng, B chuyển sang Sol trên bass Đô. Nốt đáy riêng lẻ chưa quyết định chức năng.",
    blocks(c, c),
    blocks(c, [48, 55, 59, 62]),
  ),
  "I01.02": pair(
    "Khi về Đô, nghe xem có đường Fa xuống Mi không.",
    "B thay Sol 55 bằng Fa 53 để thành Sol bảy. So đường Sol xuống Mi ở A với Fa xuống Mi ở B.",
    blocks(g, [48, 52, 60]),
    blocks(v7, [48, 52, 60]),
  ),
  "I01.03": pair(
    "Giữ Mi ở trên. Nốt Rê nằm cạnh hay cách xa Mi?",
    "B hạ Rê 62 xuống 50. Cùng bậc chín nhưng đổi khoảng cách với Mi 64.",
    blocks([36, 55, 62, 64]),
    blocks([36, 50, 55, 64]),
  ),
  "I01.04": pair(
    "Theo đường trầm từ Đô sang Fa. Chỗ giữa bước liền hay nhảy?",
    "B đặt Mi dưới Đô trưởng ở khối thứ hai. Nghe Mi lên Fa nửa cung rồi thử lại với Đô lên Fa ở A.",
    blocks(c, c, [53, 57, 60], [53, 57, 60]),
    blocks(c, [52, 55, 60], [53, 57, 60], [53, 57, 60]),
  ),
  "I01.05": pair(
    "Giữ sự chú ý ở bè giữa Sol. Khi tới Mi thứ nó còn đứng yên không?",
    "A giữ Sol 55. B đưa Sol lên 67, đổi cả thứ tự cao thấp của ba bè.",
    blocks([48, 55, 64], [52, 55, 59]),
    blocks([48, 55, 64], [52, 59, 67]),
  ),
  "I01.06": pair(
    "Ngân nốt kéo qua lúc bass về Đô. Bạn còn đợi nó bước xuống không?",
    "A giữ Sol chung. B giữ Fa qua Đô rồi xuống Mi, tạo thế treo 4–3. So trước khi đến khoảng nghỉ.",
    [
      ...blocks(v7, [48, 55], [48, 55], []),
      ...notes(0, 4, [67]),
      ...notes(4, 2, [64]),
    ],
    [
      ...blocks(v7, [48, 55], [48, 55], []),
      ...notes(0, 4, [65]),
      ...notes(4, 2, [64]),
    ],
  ),
  "I01.07": pair(
    "Ngân Mi qua hai nền. Nó là bậc ba hay bậc năm của nền sau?",
    "A giữ Đô trưởng, B chuyển sang La thứ. Mi từ bậc ba của Đô thành bậc năm của La.",
    blocks(c, c),
    blocks(c, [45, 57, 60, 64]),
  ),
  "I01.08": pair(
    "Gõ số lần đánh đàn rồi đếm số lần nền thực sự đổi.",
    "Cả hai đánh bốn lần. A giữ Đô tới nửa sau, B xen Sol sớm hơn. Thử đọc một câu trên cùng cách gõ.",
    blocks(c, c, g, g),
    blocks(c, g, c, g),
  ),
  "I01.09": pair(
    "Nghe nốt Mi sát Fa. Muốn làm rõ Mi nhất thiết phải thay nền không?",
    "B giữ các tên nốt của Fa trưởng, hạ Fa bên cạnh Mi xuống một quãng tám. Kiểm lại ở cùng mức.",
    blocks([41, 57, 60, 64, 65]),
    blocks([41, 53, 57, 60, 64]),
  ),
  "I02.01": pair(
    "Lúc chuyển lên Đô cao, nốt nào nhô khỏi nhóm?",
    "A tăng lực tại chỗ chuyển, B giữ đều. Dữ liệu lực không cho thấy ngón tay thực tế.",
    [...line(65, 67, 69), ...notes(3, 0.9, [72], 116)],
    [...line(65, 67, 69, 72)],
    true,
  ),
  "I02.02": pair(
    "Cùng ký hiệu C, nghe xem ba tiếng vào đồng thời hay nối đuôi nhau.",
    "A đánh một khối. B rải Đô, Mi, Sol cách nhau nửa phách, cùng dừng sau bốn phách.",
    notes(0, 4, [60, 64, 67]),
    [...notes(0, 4, [60]), ...notes(0.5, 3.5, [64]), ...notes(1, 3, [67])],
  ),
  "I02.03": pair(
    "Tiếng bass riêng còn đủ gợi gốc khi bỏ Đô tay trái không?",
    "B bỏ riêng Đô piano ở đáy. Tắt thử kênh bass trong dự án trước khi chọn thế bấm.",
    [...bottom(0, 4, 36), ...padUnder, ...notes(0, 4, [48])],
    [...bottom(0, 4, 36), ...padUnder],
  ),
  "I02.04": pair(
    "Đuôi nốt rải cuối chạm hay đè lên đầu câu kế?",
    "B kéo Sol thêm một phách qua đầu Fa. Thử rút cạnh phải trước khi dời cả nhóm.",
    [...line(60, 64), ...notes(2, 2, [67]), ...notes(4, 2, [65])],
    [...line(60, 64), ...notes(2, 3, [67]), ...notes(4, 2, [65])],
  ),
  "I02.05": pair(
    "Gõ đều tay trái. Tay phải có nhất thiết rơi cùng lúc?",
    "B đặt tay phải sau tay trái nửa phách, giữ nguyên các điểm tựa tay trái.",
    [0, 2, 4, 6].flatMap((t) => notes(t, 1, [48, 67])),
    [0, 2, 4, 6].flatMap((t) => [
      ...notes(t, 1, [48]),
      ...notes(t + 0.5, 1, [67]),
    ]),
  ),
  "I02.07": pair(
    "Ngân nốt trên. Hạ phần đỡ có làm rõ Sol như khi tăng riêng Sol không?",
    "A tăng lực Sol lên 110, B giữ Sol 80 và hạ hai nốt đỡ còn 50. Đổi lực cũng đổi hài âm của đàn.",
    [...notes(0, 4, [60, 64]), ...notes(0, 4, [67], 110)],
    [...notes(0, 4, [60, 64], 50), ...notes(0, 4, [67])],
  ),
  "I02.08": pair(
    "Có thể tách ba nốt bên dưới dễ như khi nghe ở quãng cao không?",
    "B chuyển cả khối lên hai quãng tám. Khoảng giữa ba phím giữ nguyên nhưng tần số cách nhau xa hơn.",
    blocks([36, 40, 43]),
    blocks([60, 64, 67]),
  ),
  "I02.09": pair(
    "Đếm thời gian chờ giữa hai tiếng đáp. Có thêm cao độ mới không?",
    "B trì hoãn nốt đáp cuối một phách. Thử tự viết một cách đáp khác chỉ với ba phím.",
    [...line(60, 64, 67), ...notes(4, 0.9, [64]), ...notes(5, 0.9, [60])],
    [...line(60, 64, 67), ...notes(4, 0.9, [64]), ...notes(6, 0.9, [60])],
  ),
  "I03.02": pair(
    "Lần theo Đô khi piano nhường cho bass. Có một khoảng trống bất ngờ không?",
    "B dời bass muộn nửa phách. A nhận ngay điểm kết của piano. Nghe cả hai rồi chọn khoảng nghỉ có chủ ý.",
    [...notes(2, 2, [60]), ...bottom(4, 2, 48)],
    [...notes(2, 2, [60]), ...bottom(4.5, 2, 48)],
  ),
  "I03.03": pair(
    "Vừa ngân ba nốt đầu vừa nghe xem bè thấp có chen lên chữ cuối không.",
    "B lùi bè thấp tới sau câu trên. Giữ nguyên độ dài và lực để phân biệt lỗi vị trí vào.",
    [...line(65, 67, 69), ...notes(2, 1, [53, 60])],
    [...line(65, 67, 69), ...notes(3, 1, [53, 60])],
  ),
  "I03.04": pair(
    "Hướng của bè dưới có trùng hướng bè trên không?",
    "Cùng nghe Mi lên Sol ở trên. A đưa Đô lên Rê, B đưa Đô xuống Si. Tự hát lại riêng bè dưới.",
    blocks([48, 64], [50, 67]),
    blocks([48, 64], [47, 67]),
  ),
  "I03.07": pair(
    "Ở cú vào ô hai, phần nào tạo đà nhờ bớt tiếng trước đó?",
    "B rút hat trong hai phách trước đích. Hai bản giữ nguyên toàn bộ tiếng sau mốc.",
    [...pulse, ...back, ...hats(...eighths)],
    [...pulse, ...back, ...hats(...eighths.filter((t) => t < 2 || t >= 4))],
    true,
  ),
  "I03.08": pair(
    "Gõ theo rim khi màu trống đổi. Dấu nào giúp bạn không mất phách?",
    "B nối cùng cách gõ sang ô hai. A bỏ rim ngay khi snare vào. Kiểm mối nối khi tắt riêng rim.",
    [...pulse, ...rim(0.5, 2.5), ...back.slice(2)],
    [...pulse, ...rim(0.5, 2.5, 4.5, 6.5), ...back.slice(2)],
  ),
  "A01.01": pair(
    "Ở lần đổi nền, thử giữ Mi trên giọng mình. Nền nào đặt Mi sát Fa?",
    "B chuyển sang Fa trưởng dưới Mi, tạo màu bảy trưởng. Nghe cả đầu nốt và lúc tắt nền để chọn nốt neo.",
    [...blocks([48, 55], [45, 60]), ...notes(0, 7, [64])],
    [...blocks([48, 55], [53, 60]), ...notes(0, 7, [64])],
  ),
  "A01.02": pair(
    "Hát nốt dẫn sát La khi nền đi về La thứ. Bạn nghe Sol hay Sol thăng?",
    "A dùng Em7. B nâng Sol lên Sol thăng thành E7, hướng về La thứ. Đây chỉ là một đích tạm.",
    blocks([40, 50, 55, 59], [45, 52, 57, 60]),
    blocks([40, 50, 56, 59], [45, 52, 57, 60]),
  ),
  "A01.03": pair(
    "Nghe bậc sáu trên Rê thứ. Nốt nào nhích lên để gợi Dorian?",
    "A dùng Si giáng, B nâng thành Si tự nhiên. Hai bản cùng về La trên nền Rê thứ.",
    [...blocks([38, 53, 57]), ...notes(1, 2, [70]), ...notes(3, 2, [69])],
    [...blocks([38, 53, 57]), ...notes(1, 2, [71]), ...notes(3, 2, [69])],
  ),
  "A01.04": pair(
    "Nghe đường bass vào Đô. Bản nào đi xuống nửa cung?",
    "A dùng vỏ Sol bảy, B dùng Rê giáng bảy lược bậc năm. Hai tiếng Si và Fa giữ nguyên trên phím, Si được viết là Đô giáng ở B.",
    blocks([43, 53, 59], c),
    blocks([49, 53, 59], c),
  ),
  "A01.05": pair(
    "Khi bass đi Đô, Đô thăng, Rê, có nghe khối đệm mới trên nốt giữa?",
    "A chỉ đặt Đô thăng ở bass. B thêm Mi, Sol và Si giáng thành hợp âm giảm bảy lướt tới Rê thứ.",
    blocks(c, [49], [50, 53, 57], []),
    blocks(c, [49, 52, 55, 58], [50, 53, 57], []),
  ),
  "A01.06": pair(
    "Giữ Mi cao và tìm Rê của đệm. Rê phải biến mất hay chỉ cần hạ xuống?",
    "B chuyển Rê 74 xuống 62. Lớp chín vẫn còn, khoảng tới Mi trên rộng hơn.",
    blocks([48, 55, 64, 74, 76]),
    blocks([48, 55, 62, 64, 76]),
  ),
  "A01.07": pair(
    "Lần theo nốt trên của Sol bảy tới Sol trên hợp âm Đô. Nó đi xuống bao xa?",
    "A dùng La rồi xuống Sol một cung. B hạ La thành La giáng, bậc chín giáng chỉ cách đích nửa cung.",
    blocks([...v7, 69], [48, 52, 60, 67]),
    blocks([...v7, 68], [48, 52, 60, 67]),
  ),
  "A01.08": pair(
    "Trong lúc nền ngắt, bạn còn đoán được chỗ về Đô từ nốt Si không?",
    "B bỏ khối Sol dưới Si trước đích, giữ nguyên nốt dẫn. Thử hát tiếp khi dừng trước Đô.",
    blocks(c, g, [43, 55, 59], c),
    blocks(c, g, [59], c),
  ),
  "A01.09": pair(
    "Khối cuối giữ nguyên. Bớt màu ở đâu để lần về nổi hơn?",
    "B bỏ nốt chín khỏi hai khối đầu. Khối át và Đô trưởng bảy cuối vẫn như cũ.",
    blocks([...c, 74], [41, 57, 60, 67], v7, [48, 55, 59, 64]),
    blocks(c, f, v7, [48, 55, 59, 64]),
  ),
  "A02.01": pair(
    "Sau La thứ chung, dấu nào xác nhận hướng về Sol?",
    "A qua Sol bảy về Đô. B dùng Rê bảy có Fa thăng rồi tới Sol. La thứ riêng lẻ chưa xác nhận chuyển giọng.",
    blocks(c, [45, 52, 60], v7, c),
    blocks(c, [45, 52, 60], [50, 54, 57, 60], g),
  ),
  "A02.02": pair(
    "Khi cả khối nhích lên một cung, khoảng im trước đó ảnh hưởng thế nào?",
    "B rút nền cũ một phách. Hai bản chuyển trực tiếp từ Đô trưởng sang Rê trưởng đúng cùng mốc.",
    blocks(c, [50, 57, 66]),
    [...notes(0, 3, c), ...notes(4, 4, [50, 57, 66])],
  ),
  "A02.03": pair(
    "Đưa tai theo Mi khi từ Đô sang Mi trưởng. Nó đứng yên hay đổi tầng?",
    "A giữ Mi 64 làm nốt nối. B dời Mi lên 76. Hai khối chỉ minh họa điểm nối, cần cả câu để xác nhận giọng.",
    blocks(c, [40, 56, 59, 64]),
    blocks(c, [40, 56, 59, 76]),
  ),
  "A02.04": pair(
    "Khi đệm sang Fa, bạn có nghe nền trầm bám Đô không?",
    "B giữ riêng Đô dưới cả hai nền. A đổi bass theo gốc. Đây là điểm tựa trầm, không cần đạp sustain.",
    [
      ...blocks([55, 60, 64], [57, 60, 65]),
      ...bottom(0, 4, 36),
      ...bottom(4, 4, 41),
    ],
    [
      ...blocks([55, 60, 64], [57, 60, 65]),
      ...bottom(0, 4, 36),
      ...bottom(4, 4, 36),
    ],
  ),
  "A02.06": pair(
    "Giữ tay gõ bốn phách trước đích Sol. Lần đổi sang Rê thứ tới sớm hơn ở đâu?",
    "A dành hai phách cho mỗi nền trước Sol. B dành một cho Đô và ba cho Rê thứ. BPM và lúc tới Sol vẫn như nhau.",
    blocks(c, [50, 53, 57], g, g),
    [
      ...notes(0, 1, c),
      ...notes(1, 3, [50, 53, 57]),
      ...notes(4, 2, g),
      ...notes(6, 2, g),
    ],
  ),
  "A03.02": pair(
    "Gõ theo kick rồi nghe khoảng cách của hat ở nửa sau mỗi phách.",
    "B kéo riêng hat yếu muộn 50 ms. Lớp kick vẫn bám phách thẳng.",
    [...pulse, ...hats(...eighths)],
    [...pulse, ...hats(...beats.flatMap((i) => [i, i + 0.6]))],
  ),
  "A03.04": pair(
    "Trong mỗi phách, hat và rim còn chạm nhau ở giữa không?",
    "Hat chia đôi. A cho rim chia đôi cùng hat, B chuyển rim sang ba phần đều. Hai lớp lại gặp nhau trên đầu phách.",
    [...hats(...eighths), ...rim(...eighths)],
    [...hats(...eighths), ...rim(...threes)],
  ),
  "A03.05": pair(
    "Đếm đến lần rim trùng lại với kick đầu ô khi nhóm nhấn dài ba móc đơn.",
    "A nhấn lại ở mỗi đầu ô. B tiếp tục nhóm ba qua vạch. Sau 24 móc đơn, tức ba ô 4/4, hai mốc gặp lại khi lặp.",
    [...kick(0, 4, 8), ...rim(0, 1.5, 3, 4, 5.5, 7, 8, 9.5, 11)],
    [...kick(0, 4, 8), ...rim(0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5)],
    false,
    12,
  ),
  "A03.06": pair(
    "Đếm năm móc đơn. Nhấn thứ hai nằm ở tiếng thứ ba hay thứ tư?",
    "A nhóm 2+3, B nhóm 3+2. Cả hai về cùng đầu ô 5/8. Gõ chậm từng cách rồi đổi chéo.",
    [...hats(...eighths.slice(0, 10)), ...kick(0, 1, 2.5, 3.5)],
    [...hats(...eighths.slice(0, 10)), ...kick(0, 1.5, 2.5, 4)],
    false,
    5,
  ),
  "A03.09": pair(
    "Rim và clap ở cùng phách nhưng bạn có nghe hai đầu tiếng tách ra không?",
    "B cho clap chậm 55 ms so với rim. So với mẫu có khoảng im đầu tương tự trước khi dời cả bè.",
    [...back, ...rim(1, 3, 5, 7), ...percussion(2, [1, 3, 5, 7])],
    [...back, ...rim(1, 3, 5, 7), ...percussion(2, [1.11, 3.11, 5.11, 7.11])],
  ),
};

const rate = 48000;
export function instrument(h: Hit) {
  return h.tone === "pad"
    ? padNames[h.note]
    : h.tone === "808"
      ? "808 Bass"
      : h.tone === "bass"
        ? "Clean Electric Bass"
        : "Grand Piano";
}
export function renderContrast(c: Contrast): [Clip, Clip] {
  const cache = new PcmCache();
  function render(row: Hit[]) {
    const pcm = new Float32Array((rate * c.beats) / 2);
    for (const h of row) {
      const start = Math.round((rate * h.at) / 2),
        name = instrument(h);
      const data = cache.sample(
        [name, h.note, h.length, h.velocity].join("/"),
        () =>
          h.tone === "pad"
            ? drum(h.note, rate, kits.Pop, h.velocity / 127)
            : voice(
                (h.tone === "piano" ? keyboards : basses)[name],
                h.note,
                h.velocity,
                Math.round((rate * h.length) / 2),
                rate,
              ),
      );
      for (let i = 0; i < data.length && start + i < pcm.length; i++)
        pcm[start + i] += data[i];
    }
    for (let i = 0; i < 144; i++) pcm[pcm.length - 1 - i] *= i / 144;
    return pcm;
  }
  const a = render(c.a),
    b = render(c.b);
  const gain = 0.78 / Math.max(0.78, inspectPcm(a).peak, inspectPcm(b).peak);
  function clip(data: Float32Array): Clip {
    return { rate, channels: [data.map((x) => x * gain)] };
  }
  return [clip(a), clip(b)];
}

export function eventMidi(h: Hit) {
  if (h.tone !== "pad") return h.note;
  const gm: Record<number, number> = {
    0: 36,
    1: 38,
    2: 39,
    3: 42,
    7: 37,
    10: 45,
  };
  const key = gm[h.note];
  if (!key) throw Error("Thiếu ánh xạ pad");
  return key;
}
export function contrastScore(c: Contrast, row: Hit[]) {
  const ppq = 1200;
  return {
    ppq,
    bpm: 120,
    beats: c.beats,
    meter: c.beats === 5 ? ("5/8" as const) : ("4/4" as const),
    notes: row.map((h) => ({
      tick: Math.round(h.at * ppq),
      length:
        h.tone === "pad" ? Math.round(0.06 * ppq) : Math.round(h.length * ppq),
      track:
        h.tone === "pad"
          ? ("Drums" as const)
          : h.tone === "piano"
            ? ("Piano" as const)
            : ("Bass" as const),
      pitch: eventMidi(h),
      velocity: h.velocity,
    })),
  };
}
