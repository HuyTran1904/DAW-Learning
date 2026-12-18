"""Recheck the baseline tutor exercise against saved analyzer measurements."""


def reassess(a: dict, b: dict) -> tuple[str, str]:
    peak = "Sample peak (dBFS)"
    hits = "Rail hits (samples)"
    rms = "RMS (dBFS)"
    if any(key not in take for take in (a, b) for key in (peak, hits, rms)):
        return "Thiếu số đo", "Phân tích lại hai bản để kiểm tra bài tập."
    if a[peak] is None:
        if b[peak] is None:
            return "Đường đi tín hiệu", "Cả hai bản vẫn im lặng. Kiểm tra mute, routing và vùng export."
        return "Đường đi tín hiệu", f"Bản B đã có tín hiệu, peak {b[peak]:.2f} dBFS. Nghe lại xem có đúng câu nhạc cần thu không."
    if b[peak] is None:
        return "Kiểm tra bản xuất", "Bản B im lặng. Kiểm tra đường tín hiệu trước khi đánh giá thay đổi."
    config = ("Duration (s)", "Sample rate (Hz)", "Channels")
    same_format = all(a.get(k) is not None and a.get(k) == b.get(k) for k in config)
    if a[hits]:
        evidence = f"Số mẫu chạm ngưỡng: A = {a[hits]}, B = {b[hits]}. "
        if not same_format:
            return "Gain staging", evidence + "Chưa xác nhận hai bản cùng độ dài, sample rate và số kênh. Xuất lại cùng cấu hình để so số đếm."
        return "Gain staging", evidence + "Cân mức phát và nghe đoạn lớn nhất để kiểm tra tiếng vỡ."
    if a[rms] is None or b[rms] is None:
        return "Thiếu số đo RMS", "Chưa đủ dữ liệu để kiểm tra bài giảm gain."
    delta = b[rms] - a[rms]
    if not same_format:
        return "Đối chiếu cấu hình", (f"RMS của B thay đổi {delta:+.2f} dB. Xuất lại cùng đoạn và cùng cấu hình "
                                      "để kiểm tra bài giảm gain.")
    return "Cân bằng âm lượng", (f"RMS của B thay đổi {delta:+.2f} dB so với A. "
            f"Bài giảm gain đặt mục tiêu −6 dB; độ lệch {abs(delta + 6):.2f} dB. "
            "Đối chiếu cùng đoạn nhạc và kiểm tra xem bạn có thay đổi gì ngoài gain không.")
