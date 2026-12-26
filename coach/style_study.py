"""Guided listening choices. The genre never changes a reading or awards points."""
from dataclasses import dataclass

from .genre_checks import genre_groups


@dataclass(frozen=True)
class Criterion:
    family: str
    title: str
    experiment: str
    listen_for: str
    requires: str


RUBRICS={
 "R&B":{
    "groove":("Độ lùi và đảo phách","Giữ nguyên lực, so một vòng ở độ trễ đích đã chọn và một vòng thẳng.",
              "Gõ theo snare. Lần nào bass vào sau vẫn giữ mạch qua cuối ô?","Cần trống và bass để nghe pocket. Một lane chỉ cho vị trí so với lưới."),
    "reference":("Nhấn nhá và độ động","Giữ timing bản chơi, chỉ chép velocity từ mẫu trên bản sao.",
                 "Nghe nhỏ hai lượt. Nốt nhấn nào còn dẫn được câu?","Cần cùng bộ tiếng. Độ lệch lực không phải điểm nhạc cảm."),
    "voicing":("Hợp âm mở rộng và dẫn bè","Giữ bass và nốt chung. Thử đưa nốt 7 hoặc 9 sang quãng tám khác nếu có.",
               "Hát bè trên qua hai hợp âm. Có chỗ nào giọng chính phải tranh cùng vùng cao độ?","Cần giai điệu chính và giọng đích để nghe độ căng rồi giải."),
    "melody":("Luyến và điểm tựa","Đàn nốt đích, hát thẳng một lượt rồi thêm lại phần luyến.",
              "Sau khi luyến, bạn còn ngân đúng nốt muốn giữ không?","Chỉ dùng phần ổn định để đo. Nốt lướt cần nghe riêng."),
    "lowend":("Chuyển động bass","Solo bass, hát theo hướng đi rồi bật kick. Tắt một nốt nối trên bản sao.",
              "Nhịp nào mất độ nảy khi bỏ nốt nối?","Cần stem riêng. Phổ không cho biết chính xác nốt trượt."),
    "vocal":("Khoảng trống cho giọng chính","Hạ bè đáp ở một chữ có luyến rồi trở về mức cũ.",
             "Bạn có thể lặp lại phần luyến và vẫn nghe điểm vào của bè đáp?","So ở cùng mức giọng chính. Chồng phổ không xác nhận mất lời."),
    "arrangement":("Độ động giữa các phần","So verse và hook khi cân mức, rồi nghe lại mức gốc.",
                   "Chuyển đoạn còn rõ nhờ đường bass, bè đáp hay chỉ vì âm lượng?","Cần stem để quy thay đổi cho từng lớp."),
 },
 "Trap":{
    "groove":("Hi-hat, chia phách và nốt dồn","Chọn đúng lane hi-hat. Đếm chậm nhóm nốt gần nhất, so chia đôi và chia bốn.",
              "Sau đoạn dồn bạn có trở lại đúng điểm nhấn? Thử hạ lực một nốt xen kẽ.","Phải biết lane nào là hat. Tốc độ dày không tự xác nhận roll."),
    "reference":("Độ đều trong roll","Giữ các nốt đầu và cuối. Thử đổi lực hai nốt giữa trên bản sao.",
                 "Nghe ở tốc độ gốc. Nhóm nào còn nghe được từng cú mà không lấn snare?","Cần cùng mốc xuất và cùng lane. Nốt dày có thể ghép nhầm."),
    "voicing":("Khoảng trống cho 808","Thử chuyển riêng nốt thấp nhất của hợp âm lên một quãng tám.",
               "Khi bật 808, bạn có còn theo được hướng trượt của bass?","MIDI hợp âm không đo được dải trầm của bộ tiếng."),
    "melody":("Khoảng nghỉ giữa câu","Hát riêng câu ngắn rồi nghe lại với 808 tại khoảng nghỉ dài nhất.",
              "Nốt tiếp theo có rõ khi phần đuôi 808 còn ngân?","Cần bản phối để nghe tương tác. Giọng đơn chỉ đối chiếu cao độ."),
    "lowend":("Kick và đuôi 808","Nghe riêng hai stem rồi ghép. Rút một đuôi 808 trước cú kick tiếp theo trên bản sao.",
              "Ở mức nghe nhỏ, cú kick nào rõ hơn và bass có còn liền mạch?","Chỉ gọi bass là 808 khi bạn xác nhận bộ tiếng. Cùng dải không đồng nghĩa che lấp."),
    "vocal":("Khoảng trống cho câu rap","Tắt ad-lib ở cuối một câu rồi nghe lại với bè đáp.",
             "Phụ âm đầu câu tiếp theo còn rõ khi bật bè phụ?","Cần đúng stem giọng. Độ rõ chữ cần người nghe đánh giá."),
    "arrangement":("Khoảng nghỉ và điểm rơi","Thử ngắt một lớp trống ngay trước hook rồi nghe hai bản cùng mức.",
                   "Đếm thời gian nghỉ và gõ lúc kick trở lại. Điểm rơi có rõ hơn?","Mức âm thấp hơn không chứng minh nhạc cụ nào đã tắt."),
 },
 "Pop":{
    "groove":("Nhịp đỡ hook","Gõ đều theo câu nhạc, thử chuyển một điểm nhấn trong bản sao.",
              "Lượt nào bạn hát chữ đầu điệp khúc dễ hơn?","Cần giai điệu và lời. Không suy ra độ bắt tai từ lưới."),
    "reference":("Lặp và thay đổi","Chơi mẫu hai lượt, chỉ biến đổi nhịp cuối ở lượt hai.",
                 "Bạn có nhận ra câu gốc khi nghe đoạn kết mới?","Mẫu MIDI chỉ là mốc tham khảo, biến thể có thể có chủ ý."),
    "voicing":("Đường giai điệu và bộ tiếng","Giữ nốt, thử tiếng đàn ngắn rồi dài với cùng mức nghe.",
               "Âm sắc nào để nốt cao nhất không lấn câu hát?","Cần nghe bộ tiếng thật cùng lead. MIDI chỉ cho cao độ."),
    "melody":("Khả năng nhớ hook","Nghe hook một lượt, nghỉ 10 giây rồi hát lại không có đàn.",
              "So nốt đầu, điểm cao nhất và nốt kết với mẫu. Ghi chỗ bạn phải nghe lại.","Một lượt nhớ lại không đo được sức hút của bài với khán giả."),
    "lowend":("Nền trầm của hook","Bật kick với bass ở verse và điệp khúc, giữ cùng mức loa.",
              "Khi thêm lớp trầm, nhịp chính có còn dễ gõ và giọng vẫn nổi?","Cần cả hai phần và giọng chính để nghe bối cảnh."),
    "vocal":("Điểm tập trung của giọng","Giữ mức lead, tắt rồi bật bè đôi trong cùng một câu hook.",
             "Nhắm mắt chép lại lời. Chữ nào khó nghe hơn khi có bè?","Đo phổ không thay cho kiểm tra lời bằng tai."),
    "arrangement":("Tương phản và trí nhớ hook","Nghe verse và hook đã cân mức. Nghỉ 10 giây rồi ngân lại câu dễ nhớ.",
                   "Bỏ một lớp ở verse rồi nghe lại. Bạn nhận ra chỗ chuyển nhờ tiết tấu, âm sắc hay lời?","Cần marker đúng phần. RMS không đánh giá được độ dễ nhớ."),
 }
}


def criteria(kind: str,genre: str) -> list[Criterion]:
    return [Criterion(family,*RUBRICS[family][kind]) for family in genre_groups([genre])
            if family in RUBRICS and kind in RUBRICS[family]]
