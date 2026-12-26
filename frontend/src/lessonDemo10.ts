import type { Trial } from "./trials10";
import type { Task } from "./vocal10";
import type { guides } from "./flGuides";

type Guide = (typeof guides)[number][0];
type Demo = { title: string; href: string; check: string };
function ab(topic: Guide, trial: Trial, check: string): Demo {
  return {
    title: "Nghe A/B · " + trial,
    href: "/studio/fl?" + new URLSearchParams({ topic, trial }),
    check,
  };
}
function take(voice: Task, check: string): Demo {
  return {
    title: "Dùng WAV riêng · " + voice,
    href: "/studio/fl?" + new URLSearchParams({ voice }),
    check,
  };
}
function instrument(name: string, check: string): Demo {
  return {
    title: "Thử tiếng · " + name,
    href: "/studio/sound?" + new URLSearchParams({ instrument: name }),
    check,
  };
}
function stems(check: string): Demo {
  return { title: "Nghe từng bè", href: "/studio/arrange", check };
}

// Match the intended comparison, never a keyword appearing incidentally in a lesson.
export const lessonDemos: Partial<Record<string, Demo>> = {
  "Z01.03": instrument(
    "Kick",
    "Thử nhận ra phần đầu và đuôi của một tiếng. Tìm lại tiếng theo tên trong Browser của bạn.",
  ),
  "Z01.06": stems(
    "So ô 1 và ô 5. Đổi vị trí nghe trong bài, không kéo lệch điểm đầu của một bè.",
  ),
  "Z02.01": stems(
    "Tải MIDI và WAV Piano của cùng đoạn. Đổi nhạc cụ phát MIDI trong FL rồi kiểm tra xem tệp WAV có đổi theo không.",
  ),
  "Z02.02": ab(
    "Reverb",
    "Reverb",
    "Nghe phần còn lại khi nguồn vừa dứt. Tắt hiệu ứng trên kênh của bạn rồi so đuôi.",
  ),
  "Z02.04": instrument(
    "Grand Piano",
    "Giữ cùng nốt và lực. So B khi bật rồi tắt Giữ vang. Trong FL rút nốt MIDI để tách độ dài lệnh khỏi đuôi.",
  ),
  "Z02.07": stems(
    "Solo Kick, sau đó Bass, rồi nghe chung. Chỉ ra bè phát cao độ dài hơn và bè giúp đếm phách.",
  ),
  "Z02.08": ab(
    "Playlist",
    "Thời điểm",
    "Gõ theo click, kiểm đầu âm tới trước hay sau. Thu nhỏ chênh lệch rồi nghe lại.",
  ),
  "F01.06": ab(
    "Piano roll",
    "Thời điểm",
    "Chỉ ra bè lệch khỏi click theo hướng nào trước khi xem lời giải.",
  ),
  "F03.05": ab(
    "Mixer",
    "Che lấp",
    "Theo dõi một nốt khi xuất hiện lớp cạnh nó. Tắt bớt lớp đệm của bạn để kiểm lại.",
  ),
  "F04.02": ab(
    "Piano roll",
    "Lực gõ",
    "Đếm bốn cú. Đánh dấu trọng âm đổi ở đâu khi giữ lưới cố định.",
  ),
  "F04.04": ab(
    "Piano roll",
    "Groove",
    "Khoanh riêng cú cần dịch trước khi thử nắn toàn bộ.",
  ),
  "F04.05": stems(
    "So Kick và HiHat riêng. Bỏ một bè, tự gõ phần còn thiếu rồi mở lại để đối chiếu.",
  ),
  "F04.06": ab(
    "Mixer",
    "Kick và bass",
    "Kiểm đầu kick khi đổi mức bass. Sau đó thử rút nốt bass trong bản của bạn.",
  ),
  "F04.07": ab(
    "Channel Rack",
    "Swing",
    "So khoảng cách giữa các cặp cú. Thử chênh lệch nhỏ trước khi thay nhiều nốt.",
  ),
  "F05.02": ab(
    "Mixer",
    "Méo",
    "Nghe cạnh gắt của âm lớn. Mẫu chỉ minh họa dạng méo, cần xem từng đồng hồ để tìm nơi quá tải.",
  ),
  "F05.06": ab(
    "Mixer",
    "Pan",
    "Xác định phía dịch chuyển. Kiểm lại trên hai kênh trước khi gộp mono.",
  ),
  "F05.07": ab(
    "Mixer",
    "Triệt pha",
    "Nghe ở mức nhỏ rồi bật mono. Nếu im, trả lại stereo thay vì tăng âm lượng.",
  ),
  "P02.01": ab(
    "Piano roll",
    "Lực gõ",
    "Nhẩm vị trí mạnh và yếu qua hai lượt. Trở về đoạn của bạn, chỉ đổi lực một hàng trống.",
  ),
  "P02.03": ab(
    "Channel Rack",
    "Swing",
    "Đếm vị trí xen giữa hai phách. So cảm giác lắc khi giảm chênh lệch.",
  ),
  "P02.05": ab(
    "Piano roll",
    "Groove",
    "Kiểm xem mọi cú cùng lệch hay chỉ một cú. Giữ bè mốc khi sửa.",
  ),
  "P02.06": ab(
    "Mixer",
    "Kick và bass",
    "Tách lỗi cân mức khỏi lỗi lệch nhịp. Nếu đổi mức vẫn khựng, soi lại đầu nốt trong Piano roll.",
  ),
  "P02.07": instrument(
    "Hat mở",
    "Nghe đuôi Hat mở của B rồi đổi sang Hat kín. Kiểm thời gian còn lại trước cú sau trong bản của bạn.",
  ),
  "P03.01": instrument(
    "Finger Bass",
    "Đổi nốt từng bán âm. Ngân theo phần thân sau đầu gảy rồi đối chiếu trên phím.",
  ),
  "P03.02": instrument(
    "Sub Bass",
    "Thử hai nốt cách nhau một quãng tám ở mức nhỏ. Nếu nốt thấp mất trên loa, kiểm bằng tai nghe.",
  ),
  "P03.04": ab(
    "Mixer",
    "Kick và bass",
    "Chọn bè làm nền cho vùng thấp. Kiểm xem còn nghe rõ đầu kick ở cả hai mức bass không.",
  ),
  "P03.05": instrument(
    "808 Bass",
    "Tắt trượt, giữ một nốt, ngân theo đuôi. Mẫu không cho biết tông bản 808 của bạn.",
  ),
  "P03.07": instrument(
    "Sub Bass",
    "So B trước và sau khi thêm hài. Thử ở cùng mức trên loa nhỏ, nghe cả độ rõ lẫn cạnh gắt.",
  ),
  "P04.09": ab(
    "Mixer",
    "Che lấp",
    "Bám theo nốt chính khi có âm cạnh nó. Thử bỏ một nốt đệm trước khi tăng fader giai điệu.",
  ),
  "P05.03": instrument(
    "Lead",
    "So B sau khi tăng riêng Attack. Đưa về cũ rồi tăng riêng Release, nghe khoảng giữa hai câu.",
  ),
  "P05.04": instrument(
    "Warm Pad",
    "Giữ nốt và hình sóng, hạ dần cutoff của B. Dừng ở chỗ mất chi tiết cần cho câu.",
  ),
  "P05.05": ab(
    "Channel Rack",
    "Đầu âm",
    "Gõ theo thời điểm tai cảm thấy cú đánh bắt đầu. Kiểm xem phần thân có đổi theo không.",
  ),
  "P05.06": instrument(
    "Ambient Pad",
    "So B khi độ sâu LFO về 0 rồi tăng dần. Nghe nhịp chuyển động ở phần giữ nốt.",
  ),
  "P06.01": stems(
    "Chọn 24 ô, chuyển lần lượt qua các mốc. Ghi một thay đổi giữa hai đoạn rồi làm lại bằng chất liệu riêng.",
  ),
  "P06.07": stems(
    "Tắt một bè ngay trước mốc chuyển rồi bật lại. So cảm giác vào đoạn với bản A.",
  ),
  "P07.05": ab(
    "Mixer",
    "Mức giọng",
    "Dùng một câu ngắn bạn có quyền sử dụng. Ghi lại chữ đầu tiên bị nền che khi mức giọng đổi.",
  ),
  "I02.06": instrument(
    "Grand Piano",
    "So độ ngân của cùng một nốt B khi bật và tắt giữ vang. Thời điểm nhả thực tế cần kiểm trên MIDI riêng.",
  ),
  "I03.05": stems(
    "Hạ một bè giữa câu trong B, chuyển qua A và hỏi phần nào mất độ dày. Kiểm lại sau cân mức trong FL.",
  ),
  "I04.02": take(
    "Góc micro",
    "Dùng hai lượt cùng khoảng cách, chỉ đổi góc. Chú ý cả tiếng bụp lẫn độ sáng của nguyên âm.",
  ),
  "I04.05": take(
    "Ghép lượt",
    "Dời mốc qua khoảng nghỉ. So màu giọng hai phía và nghe xem có mất đầu chữ sau không.",
  ),
  "I04.06": take(
    "Hơi thở",
    "Đánh dấu đúng hơi trước chữ. Kiểm câu có bị đứt hoặc mất phụ âm khi giảm hơi không.",
  ),
  "I04.07": take(
    "Sửa thời điểm",
    "So hai bản cùng mốc, chỉ sửa một phụ âm. Kiểm chữ kế có còn đúng phách không.",
  ),
  "I04.08": take(
    "Sửa cao độ",
    "So bản gốc và bản đã chỉnh. Nghe độ ổn định lẫn đường rung ở đuôi.",
  ),
  "I04.09": ab(
    "Mixer",
    "Mức giọng",
    "Thử fader trước EQ. Nếu chỉ vài chữ mất, đánh dấu chúng trên Playlist.",
  ),
  "I05.04": ab(
    "Mixer",
    "Che lấp",
    "Nghe nốt chính trước và sau khi có lớp cạnh nó, rồi thử tắt riêng bè nghi ngờ trong mix.",
  ),
  "I05.06": ab(
    "EQ",
    "EQ",
    "Đoán vùng bị thay đổi, thu nhỏ chênh lệch và nghe ở cả bối cảnh có nền.",
  ),
  "I05.07": take(
    "EQ",
    "Nghe phần thân nguyên âm khi hạ một dải. Kiểm độ rõ ở âm lượng thấp.",
  ),
  "I06.01": ab(
    "Automation",
    "Độ động",
    "Ghi đường mức của một câu. Đánh dấu phần mạnh nhất trước khi nhìn dạng sóng.",
  ),
  "I06.02": ab(
    "Nén",
    "Nén",
    "So tỷ lệ đầu và đuôi trong cùng một nốt rồi quan sát gain reduction trên bộ nén của bạn.",
  ),
  "I06.05": ab(
    "Sidechain",
    "Sidechain",
    "Tập trung vào lúc bass trở lại sau kick. Kiểm độ dài hồi với nhịp tiếp theo.",
  ),
  "I06.06": ab(
    "Reverb",
    "Reverb",
    "Thử ở bối cảnh cùng nền. Đếm khoảng trống còn lại giữa đuôi vang và nguồn kế.",
  ),
  "I06.07": ab(
    "Delay",
    "Delay",
    "Gõ theo lần vọng đầu. Đặt thời gian lặp trong FL sao cho còn nghe rõ chữ sau.",
  ),
  "I06.08": ab(
    "Mixer",
    "Độ rộng",
    "So A và B ở stereo, sau đó mono. Ghi chi tiết nào đổi vị trí và chi tiết nào yếu đi.",
  ),
  "I06.09": ab(
    "Automation",
    "Độ động",
    "Thử vẽ lại đường mức bằng hai điểm. Kiểm nghe ở ngay đường nối trước khi thêm điểm.",
  ),
  "A03.01": ab(
    "Piano roll",
    "Thời điểm",
    "So với mốc click ở chênh lệch nhỏ. Xác định hướng dịch trước khi đo số mili giây.",
  ),
  "A03.03": ab(
    "Piano roll",
    "Groove",
    "So với bài Thời điểm trong cùng phòng. Phân biệt lỗi một cú với độ trễ cả bè.",
  ),
  "A04.06": ab(
    "Mixer",
    "Triệt pha",
    "Kiểm mono và stereo. Ví dụ đảo cực hoàn toàn, lệch thời gian thật có thể chỉ làm mỏng một vùng.",
  ),
  "A05.03": take(
    "Lớp giọng",
    "Nghe các phụ âm bật hai lần. So ở mức lớp phụ nhỏ trước khi dịch điểm đầu.",
  ),
  "A05.04": take(
    "Bè hòa âm",
    "Chọn đoạn có chuyển hợp âm. Theo dõi nốt bè ngay hai phía của mốc đổi.",
  ),
  "A05.06": take(
    "Giảm xì",
    "Đặt mốc vào âm xát. Dừng giảm khi phụ âm kế nghe thiếu nét.",
  ),
  "A05.07": take(
    "Khoảng cách micro",
    "Giữ hướng thu và gain. So độ bụp với phần trầm của nguyên âm ngay sau nó.",
  ),
  "A05.08": take(
    "Delay",
    "Chọn đoạn kết một câu. Dùng automation trong FL để so tiếng lặp trên toàn câu và riêng chữ cuối.",
  ),
  "A06.02": ab(
    "Mixer",
    "Bão hòa",
    "Cân mức, so độ dày khi nghe nhỏ. Kiểm cả vùng cạnh gắt do hài mới.",
  ),
  "A06.07": ab(
    "Mixer",
    "Triệt pha",
    "Dùng mẫu làm mốc nghe cực tính. Trong FL bật tắt send rồi kiểm lại thời gian bù trễ.",
  ),
  "A06.08": ab(
    "Automation",
    "Độ động",
    "Vẽ lại đường mức rồi thay điểm nhấn theo ý nghĩa một câu hát của bạn.",
  ),
  "A07.03": ab(
    "Xuất WAV",
    "Giới hạn đỉnh",
    "So tiếp với bài Méo. Kiểm đỉnh bằng số đo, không nhận dạng bộ xử lý chỉ bằng tai.",
  ),
  "A07.05": ab(
    "Xuất WAV",
    "Giới hạn đỉnh",
    "Giữ mức nghe nhỏ, so đầu âm với đuôi. Thử lại trên limiter của bạn sau khi cân mức ra.",
  ),
  "A08.04": stems(
    "Solo hai bè luân phiên rồi hoán đổi tiếng trong FL với cùng MIDI. Kiểm vai trò nào còn đọc được.",
  ),
  "R04.03": stems(
    "Tải hai WAV bè gốc, đặt cùng vạch đầu và giữ cả khoảng im. So ô cuối với bản tổng gốc.",
  ),
};
