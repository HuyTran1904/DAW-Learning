"""Listening prompts selected by the learner's tags, independent of audio analysis."""

PROMPTS = {
    "Pop": {
        "melody": "Hát lại câu hook sau mỗi bản. Nốt đích có còn dễ nhận ra sau chỗ luyến?",
        "voicing": "Bật giai điệu trên nền hợp âm. Nốt cao của đàn có trùng và che câu hook?",
        "pocket": "Gõ phách cùng câu điệp khúc. Ở bản nào bạn vào được chữ đầu dễ hơn?",
        "arrangement": "Nghe từ cuối verse, ghi lúc bạn nhận ra hook rồi so hai mốc A/B.",
        "selection": "Bật phần đệm điệp khúc. Bạn có còn ngân theo được bè chính khi nghe nhỏ?",
        "design": "Lặp hai nốt liên tiếp của hook. Đuôi nốt trước có lấn vào đầu nốt sau?",
        "vocal": "Tắt rồi bật bè đôi ở câu hook. Ghi chữ nào khó nghe khi hai bè cùng vào.",
        "lowend": "Gõ theo kick lúc vào điệp khúc. Khi thêm bass, bạn có bỏ sót cú nào?",
        "mixing": "Chuyển điệp khúc sang mono. So độ rõ của hook với phần đệm ở cả hai bản.",
        "mastering": "Cân mức phát rồi so tiếng trống đầu điệp khúc với câu hát ngay sau đó.",
    },
    "Ballad": {
        "melody": "Nghe riêng phần giữ cuối câu rồi cả chỗ luyến. Nốt nào bạn nghe là điểm dừng?",
        "voicing": "Giữ pedal như nhau, nghe nốt cao của đàn khi giọng hát ngân cuối câu.",
        "pocket": "Đếm chậm qua khoảng nghỉ. Ở bản nào bè đệm trở lại hợp với nhịp lấy hơi hơn?",
        "arrangement": "So khoảng lặng sau chữ cuối verse và độ rõ của chữ đầu chorus.",
        "selection": "Phát nhẹ câu hát với từng âm đệm. Bạn còn nghe rõ hơi thở ở cuối câu nào?",
        "design": "Nghe lúc nhả phím rồi tới hợp âm tiếp theo. Đuôi nốt có nối hai hợp âm như ý?",
        "vocal": "Solo từng bè ở âm cuối rồi bật cùng nhau. Hai bè ngắt lời ở cùng một chỗ không?",
        "lowend": "Nghe nốt bass ngân qua lần đổi hợp âm. Kick tiếp theo còn rõ khi bật lại đàn?",
        "mixing": "So stereo và mono khi giọng ngừng. Đuôi vang của đàn còn nghe được tới đâu?",
        "mastering": "Cân mức ở câu hát mạnh, quay lại câu nhẹ và so mức tương phản bạn nghe được.",
    },
    "R&B": {
        "melody": "Hát chậm đoạn chạy nốt rồi nghe bản gốc. Nốt nào chỉ lướt qua trước nốt đích?",
        "voicing": "Nghe riêng nốt giữa của đàn rồi bật bè hát. Ghi chỗ hai đường giai điệu giao nhau.",
        "pocket": "Gõ theo snare, tắt click rồi so độ trễ của bè đệm qua hai lần lặp.",
        "arrangement": "So câu hát chính với câu đáp lúc vào chorus. Câu đáp còn đủ khoảng trống không?",
        "selection": "Bật từng âm đệm dưới cùng câu luyến. Bản nào giúp bạn nghe từng nốt rõ hơn?",
        "design": "Lặp một nhịp đàn ngắt. Nghe xem phần ngân có che tiếng nhấn lệch phách kế tiếp.",
        "vocal": "Tắt rồi bật bè đôi ở chỗ luyến. Bạn còn phân biệt được đường nét giọng chính?",
        "lowend": "Ngân theo đường bass khi bật rồi tắt kick. Ghi nốt đảo phách khó nghe nhất.",
        "mixing": "Chuyển sang mono ở câu có bè đáp. So độ rõ của bè hai bên với giọng giữa.",
        "mastering": "Cân mức rồi so độ nảy của snare ở chỗ bass ngân dưới câu hát.",
    },
    "Trap": {
        "melody": "Nghe câu giai điệu khi tắt rồi bật 808. Bạn còn nghe rõ nốt đích qua đoạn trượt bass?",
        "voicing": "Bật 808 dưới hợp âm. So nốt thấp nhất của đàn với điểm dừng của cú trượt bass.",
        "pocket": "Đếm phách đen xuyên qua đoạn hi-hat dồn. So vị trí bè chính với cú snare kế tiếp.",
        "arrangement": "Nghe từ nhịp trước hook. Ghi lúc 808 trở lại và so với vị trí chữ đầu.",
        "selection": "Bật hi-hat cùng bè chính. Âm nào giúp bạn phân biệt hai bè khi nghe nhỏ?",
        "design": "Nghe nốt ngắn nhất trong vòng lặp. Phần đuôi có che khoảng ngắt trước cú kick?",
        "vocal": "Tắt rồi bật bè đôi ở câu rap nhanh. Ghi âm tiết nào bị lặp hoặc mất phụ âm đầu.",
        "lowend": "Lặp chỗ kick rơi trên đuôi 808. Bạn có gõ theo được từng cú khi bass trượt nốt?",
        "mixing": "So stereo và mono ở đoạn 808 trượt nốt. Nốt nào hụt so với kick?",
        "mastering": "Cân mức rồi nghe từng cú kick khi 808 vào. Ghi mốc tiếng đầu bị bẹt hoặc rè nếu có.",
    },
}


GENRE_FAMILIES = {
    "R&B": r"r\s*(?:&|n)\s*b|rhythm\s+(?:and|&)\s+blues|soul",
    "Trap": r"trap",
    "Pop": r"pop|mandopop|[vckj]pop|synthpop|electropop",
    "Ballad": r"ballad",
}


def genre_groups(tags: list[str]) -> list[str]:
    """Listening families only. A tag never changes an audio measurement."""
    import re
    import unicodedata
    labels=[unicodedata.normalize("NFKC",tag).casefold() for tag in tags]
    return sorted(group for group,expr in GENRE_FAMILIES.items()
                  if any(re.search(r"\b(?:"+expr+r")\b",label) for label in labels))


def listening_checks(skill: str, tags: list[str]) -> dict[str, str]:
    return {group: PROMPTS[group][skill] for group in genre_groups(tags)}
