from dataclasses import dataclass

from .audio import Report


INSUFFICIENT_EVIDENCE = "Chưa đủ dữ liệu để đánh giá"


@dataclass(frozen=True)
class Check:
    title: str
    evidence: str
    limitation: str
    action: str


def level_check(report: Report) -> Check:
    if report.peak == 0:
        return Check(
            INSUFFICIENT_EVIDENCE,
            "Sample peak và RMS đều bằng 0 FS. Mọi mẫu sau giải mã đều bằng 0.",
            "Tệp im lặng không cho biết track bị mute, định tuyến sai hay vùng xuất không có nhạc.",
            "Trong FL Studio, phát vùng cần xuất và theo dõi meter ở Mixer insert rồi ở Master. "
            "Kiểm tra mute và vùng chọn, xuất lại đúng đoạn rồi xác nhận waveform có tín hiệu.",
        )

    evidence = (f"Sample peak {report.peak:.4g} FS · RMS {report.rms:.4g} FS · "
                f"{report.rail_hits:,} mẫu chạm hoặc vượt toàn thang.")
    if report.container == "MP3":
        return Check(
            "Kiểm tra với WAV gốc",
            evidence + " Các số đo lấy từ MP3 sau giải mã.",
            "Mã hóa MP3 có thể làm thay đổi đỉnh. Số mẫu chạm ngưỡng không xác định clipping trong bản nguồn.",
            "Trong FL Studio, xuất cùng đoạn dưới dạng WAV. Đo lại, cân mức phát hai bản và nghe đoạn lớn nhất.",
        )
    if report.rail_hits:
        return Check(
            "Nghe lại chỗ tín hiệu chạm ngưỡng",
            evidence,
            "Mẫu chạm ngưỡng là dấu hiệu cần kiểm tra. Số đếm không xác định méo nghe được hoặc tầng nào gây ra.",
            "Trong FL Studio, lặp vùng lớn nhất. Quan sát meter từng Mixer insert và Master, rồi nghe khi bật/tắt "
            "từng hiệu ứng. Giảm gain ở tầng đầu tiên có dấu hiệu quá mức, xuất cùng đoạn và so lại ở cùng mức nghe.",
        )
    return Check(
        "Thử giảm gain 6 dB",
        evidence,
        "Sample peak không đo đỉnh giữa hai mẫu. Tệp đã qua xử lý vẫn có thể chứa méo dù không chạm toàn thang.",
        "Xuất WAV A. Trong FL Studio, dùng núm Volume của Fruity Balance ở cuối chuỗi Master để giảm 6 dB, giữ nguyên "
        "hiệu ứng và vùng xuất, rồi xuất WAV B. Kiểm tra peak và RMS của B giảm khoảng 6 dB. "
        "Bật cân mức trong So sánh tham chiếu để nghe xem âm sắc có đổi không.",
    )


def loudness_note(report: Report) -> str:
    if report.lufs is None:
        if report.peak == 0:
            reason = "Tệp im lặng nên không có loudness tích hợp để so."
        elif len(report.samples) < .4 * report.rate:
            reason = "Tệp ngắn hơn một khối đo 0,4 giây."
        else:
            reason = "Không có kết quả hữu hạn sau bước lọc và loại khối dưới ngưỡng."
        return f"{INSUFFICIENT_EVIDENCE} loudness. {reason} Hãy xuất một đoạn dài hơn có tín hiệu nghe rõ."
    return (f"Loudness tích hợp của đoạn là {report.lufs:.1f} LUFS. Chỉ số này phụ thuộc nội dung và độ dài đoạn. "
            "Khi so hai bản xuất cùng đoạn, bật cân loudness và nghe lại thay đổi ở cùng mức phát.")
