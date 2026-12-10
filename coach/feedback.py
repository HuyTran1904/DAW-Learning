from .audio import Report


def feedback(report: Report) -> list[str]:
    if report.rail_hits:
        level = (f"{report.rail_hits} mẫu chạm toàn thang. Có thể gain đầu vào quá cao. "
                 "Nghe lại đoạn lớn nhất, giảm input gain và thu lại. So sánh số mẫu chạm ngưỡng giữa hai lần thu. "
                 "Phép đếm chính xác trên mẫu giải mã; một mẫu chạm ngưỡng chưa đủ để kết luận méo.")
    elif report.peak == 0:
        level = "Peak bằng 0. Kiểm tra routing và mute trong DAW, thu lại rồi kiểm tra waveform."
    else:
        level = (f"Peak {report.peak:.4g} FS, không có mẫu chạm toàn thang. "
                 "Thử đổi gain −6 dB rồi xuất lại. Peak và RMS sẽ giảm gần một nửa nếu chỉ thay đổi gain. "
                 "Sample peak không đo đỉnh giữa các mẫu.")
    loudness = ("Chưa đo được LUFS. Hãy chọn đoạn có tín hiệu dài ít nhất 0,4 giây."
                if report.lufs is None else
                f"{report.lufs:.1f} LUFS là loudness tích hợp trên toàn đoạn. Hãy cân mức nghe khi so sánh hai bản xuất.")
    if report.mime_type == "audio/mpeg":
        level = (f"MP3 sau giải mã có peak {report.peak:.4g} FS và {report.rail_hits} mẫu chạm hoặc vượt toàn thang. "
                 "Nén MP3 có thể làm thay đổi đỉnh. Để kiểm tra clipping ở nguồn, hãy đo thêm bản WAV xuất từ cùng dự án.")
    return [level, loudness]
