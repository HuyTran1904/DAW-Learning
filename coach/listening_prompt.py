from .ear_practice import EXERCISES


def listening_prompt(topic: str, level: int) -> str:
    if topic == "Cao độ":
        return ("Nghe hai nốt liên tiếp. So độ cao của nốt sau với nốt đầu.")
    elif topic == "Hòa âm":
        return ("Nghe nốt gốc rồi hợp âm. Tập trung vào nốt bậc ba để phân biệt trưởng và thứ.")
    elif topic == "Tiết tấu":
        return ("Gõ theo hai chuỗi click. So khoảng cách giữa các tiếng liên tiếp.")
    elif topic == "Cân bằng âm sắc":
        return ("Nghe phần trầm so với nốt cao trong từng đoạn, rồi đối chiếu hai đoạn.")
    elif topic in EXERCISES:
        return (EXERCISES[topic].prompt)
    elif topic == "Nhận diện quãng":
        return ("Nghe lần lượt hai nốt rồi chọn tên quãng giữa chúng. Ở mức 3, nốt sau có thể đi xuống.")
    elif topic == "Thế đảo hợp âm":
        return ("Nghe nốt gốc, sau đó nghe hợp âm và tìm nốt trầm nhất." if level < 2 else
                   "Nghe cùng một hợp âm hai lần. Xác định thế đảo từ các quãng giữa ba bè.")
    elif topic == "Bass và phách":
        return ("A có bass trùng click. Trong B, nghe vị trí bass so với tiếng click cao.")
    elif topic == "Swing":
        return ("Gõ theo tiếng phách thấp ở cả A và B. So thời điểm xuất hiện của nốt cao chen giữa các phách.")
    elif topic == "Tương phản động":
        return ("Mỗi đoạn có bốn nốt mạnh, nhẹ xen kẽ. Nghe khoảng chênh giữa các nốt trong B so với A.")
    elif topic == "Đuôi delay":
        return ("Nghe các tiếng vọng sau nốt đầu. So tốc độ nhỏ dần của tiếng vọng trong B với A.")
    elif topic == "Nhận diện tần số":
        return ("A gồm sáu âm sin. Trong B, một âm nổi lên so với các âm còn lại. Chọn tần số của âm đó.")
    elif topic == "Mono và stereo":
        return ("Dùng tai nghe hoặc hai loa và tắt chế độ mono của thiết bị. Đoạn nào có hai kênh giống nhau?")
    elif topic == "Vị trí stereo":
        return ("Dùng tai nghe hoặc hai loa trái/phải. A nằm giữa. Chọn phía bạn nghe thấy ở B.")
    elif topic == "Attack của compressor":
        return ("So đầu nốt mạnh của B với A. Attack càng ngắn, compressor càng nhanh hạ mức sau khi tín hiệu vượt ngưỡng.")
    elif topic == "Release của compressor":
        return ("So tốc độ âm nền hồi lại sau mỗi nốt mạnh trong B với A. Hai đoạn đã cân RMS.")
    elif topic == "EQ dải giữa":
        return ("Mỗi đoạn có ba âm sin. So mức của âm giữa với hai âm còn lại khi chuyển từ A sang B.")
    elif topic == "Saturation":
        return ("Nghe các họa âm phía trên nốt gốc. Chọn mức drive ở B so với A.")
    elif topic == "Đuôi reverb":
        return ("Nghe phần vang sau tiếng gõ. So thời gian tiếng vang nhỏ dần trong B với A.")
    elif topic == "Độ lệch cao độ":
        return ("Ngân theo A và giữ nốt khi B vang lên. B có thể trùng A hoặc lệch chưa tới một bán âm.")
    elif topic == "Hợp âm bảy":
        return ("A là nốt gốc. Trong B, nghe khoảng cách từ gốc đến nốt ba, năm và bảy của hợp âm.")
    elif topic == "Chuyển hợp âm sau V7":
        return (("A là hợp âm chủ I. " if level == 0 else "A là hợp âm ii7. ") +
                   "Trong B, nghe V7 rồi xác định hợp âm cuối. Ở mức 3, hai đáp án có cùng nốt trầm.")
    elif topic == "Xác định BPM":
        return ("A là mốc 120 BPM. Gõ theo B và chọn tốc độ của B. Khi lặp, bỏ qua khoảng nối cuối đoạn.")
    elif topic == "Chia phách":
        return ("A đánh phách bằng tiếng thấp. Trong B, đếm số tiếng cao trong một phách, kể cả tiếng trùng đầu phách.")
    elif topic == "Nhấn lệch phách":
        return ("A có các tiếng cao đều nhau. Trong B, nghe tiếng cao mạnh hơn nằm ở đâu so với tiếng phách thấp.")
    raise ValueError('Unknown topic')
