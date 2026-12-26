"""Only send a pair when the learner requests it on a documented lesson."""
from base64 import b64encode
from io import BytesIO

from scipy.io import wavfile

from coach.chord_search import Ninth, ninth_chord, written_example
from coach.harmony_listening import STUDIES
from coach.score_example import OCTAVE, chord_contrast, ninth_contrast
from coach import arrangement_listening as arrangement, fl_rhythm_listening as rhythm, fl_vocal_listening as vocal
from coach.mix_examples import LESSONS, RATE, preview
from .mix_coach import Advice, ArrangementMap, CoachClip, RhythmHit, RhythmMap


def _teach_ninth(answer: Advice, chord: Ninth) -> None:
    before = answer.summary, answer.next_action, answer.explanation, answer.verify
    third, seventh, ninth = chord.notes[1], chord.notes[3], chord.notes[4]
    answer.symbol = chord.name
    quality = "trưởng" if "maj9" in chord.name else "thứ" if "m9" in chord.name else "át"
    answer.summary = f"{chord.name} · Hợp âm chín {quality} gồm những nốt nào?"
    answer.explanation = (
        f"Bắt đầu với {chord.name[:-1]}7 rồi thêm {ninth} ở quãng trên. "
        f"Nốt bậc ba là {third}, nốt bậc bảy là {seventh}."
    )
    answer.next_action = f"Xếp từ thấp lên cao · {' – '.join(chord.notes)}. Giữ các nốt cùng lúc."
    answer.verify = f"Tắt riêng {ninth} ở trên cùng rồi bật lại. Bốn nốt còn lại có giữ nguyên không?"
    answer.practice = f"Trong 5 phút · Viết {chord.name} từ trí nhớ. So với năm nốt trên rồi thử đổi thế tay."
    answer.limitations.append(
        "Các nốt được tính từ ký hiệu bạn nhập, ở thế gốc. Ví dụ trong nguồn có thể dùng nốt gốc khác."
    )
    after = answer.summary, answer.next_action, answer.explanation, answer.verify
    for claim in answer.claims:
        if claim.text in before:
            claim.text = after[before.index(claim.text)]


def illustrate_mix(answer: Advice, *, requested: bool, notation: str = "") -> None:
    if (answer.scope != "knowledge" or len(answer.sources) != 1 or answer.clips
            or answer.observations or answer.missing_inputs or answer.listen_window):
        return
    sid = answer.sources[0].id.partition(":")[0]
    lesson = LESSONS.get(sid)
    if answer.topic != "ref-" + sid:
        return
    ninth = ninth_chord(notation, sid)
    example = written_example(notation, sid)
    score = chord_contrast(example) if example else OCTAVE if sid == "lm-19-tone" else None
    if ninth:
        _teach_ninth(answer, ninth)
        score = ninth_contrast(ninth)
    if example:
        answer.symbol = example.symbol
        old = (answer.summary, answer.next_action)
        subject = "Tìm nốt bảy và nốt mười ba" if example.adds_seventh else "Xác định nốt biến âm"
        answer.summary = f"{subject} trong {example.symbol}"
        answer.next_action = example.instruction
        # Only update the presentation fields, never label a computed
        # spelling as a verbatim explanation or verification from the book.
        for claim in answer.claims:
            if claim.kind == "creative_option" and claim.text in old:
                claim.text = (answer.summary, answer.next_action)[old.index(claim.text)]
        answer.limitations.append(
            "Mẫu nghe tính từ ký hiệu bạn nhập. Bài tập trong DAW giữ ví dụ gốc của giáo trình."
        )
    if score:
        answer.mix_prompt = score.prompt
    elif lesson:
        answer.mix_prompt = lesson.prompt
    else:
        return
    if not requested:
        return
    study = STUDIES.get(sid)
    if score:
        scores = list(score.a.labels), list(score.b.labels)
        labels = "A · " + score.a.name, "B · " + score.b.name
    else:
        assert lesson is not None
        scores = (study.a.labels, study.b.labels) if study else (None, None)
        labels = lesson.first, lesson.second
    signals, maps = preview(sid, score=score)
    for i, (label, signal, steps, peaks) in enumerate(zip(labels, signals, scores, maps, strict=True)):
        audio = BytesIO()
        wavfile.write(audio, RATE, signal)
        guide = ArrangementMap(bpm=arrangement.BPM, bars=arrangement.BARS,
                               tracks=list(arrangement.TRACKS), peaks=peaks) if peaks else None
        timing = None
        if sid in rhythm.CUES:
            timing = RhythmMap(bpm=rhythm.BPM, hits=[
                RhythmHit(start_ms=h.start_ms, duration_ms=h.duration_ms, level=h.level,
                          hz=None if h.noise else h.hz) for h in rhythm.score(sid, i == 1)
            ])
        pitches = vocal.guide(sid, i == 1) if sid in vocal.CUES else None
        answer.clips.append(CoachClip(name=label, harmony=steps, arrangement=guide, rhythm=timing, pitches=pitches,
                                      wav=b64encode(audio.getvalue()).decode("ascii")))
    answer.mode = "Minh họa trên máy"
    answer.demo_seconds = len(signals[0]) / RATE
    # Keep checks for the learner's own recording inside the DAW exercise.
    # The synthesized tones have no sung words for a learner to count.
    answer.practice += " " + answer.verify
    answer.verify = "Đổi thứ tự nghe, thử B trước rồi A. Bạn còn nhận ra cùng một thay đổi không?"
    if sid in vocal.CUES:
        answer.reflection = "Thử ngân theo hai lượt. Bạn nghe sự khác biệt ở cao độ, thời gian hay màu tiếng?"
        answer.limitations.append(
            "Âm tổng hợp trên máy để nghe một nguyên lý. Đường cao độ lấy từ nốt dùng tạo mẫu. "
            "Ví dụ không tái tạo thuật toán plugin, không phân tích bản thu hay đánh giá cách hát của bạn."
        )
        return
    if sid in rhythm.CUES:
        answer.reflection = "Gõ theo mốc trầm rồi thử lại khi ẩn sơ đồ. Bạn nghe thấy khác biệt ở phách nào?"
        answer.limitations.append(
            "Âm tổng hợp trên máy. Sơ đồ biểu diễn vị trí và độ dài âm trong ví dụ, "
            "không đo bản thu của bạn hay mô phỏng thuật toán của FL Studio."
        )
        return
    if sid in arrangement.CUES:
        answer.reflection = "Bạn nhận ra thay đổi ở ô nào? Thử đếm lại khi giấu sơ đồ."
        answer.limitations.append(
            "Ví dụ tổng hợp bốn ô nhịp trên máy. Sơ đồ cho thấy mức đỉnh tương đối trong từng bè. "
            "Đây là hai cách phối mẫu, âm thanh trong dự án riêng còn phụ thuộc nhạc cụ và hiệu ứng."
        )
        return
    if ninth:
        answer.reflection = "Hát nốt đầu rồi tìm lại nốt đó trong hợp âm cuối của B."
        answer.limitations.append("Hai ví dụ tổng hợp, cùng mức cho từng nốt. Thêm nốt có thể làm đổi độ lớn.")
        return
    if score is OCTAVE:
        answer.reflection = "Hát nốt đầu và nốt cuối. Khoảng cách giữa hai đầu có đổi không?"
        answer.limitations.append(
            "Âm tổng hợp trên máy. Hai lượt cùng thời lượng nên tốc độ phát từng nốt cũng khác nhau."
        )
        return
    if study:
        answer.reflection = "Bạn nghe thấy sự thay đổi ở ô nào? Thử hát lại một bè trước khi xem tên nốt."
        answer.limitations.append(
            "Âm tổng hợp trên máy minh họa một cách xếp nốt. Đoạn ngắn chưa đủ xác định giọng hoặc phong cách của cả bài."
        )
        return
    answer.reflection = "Bạn muốn giữ cách xử lý nào cho bài của mình? Vì sao?"
    answer.limitations.append(
        "Âm tổng hợp để nghe một nguyên lý. Ví dụ không dùng thuật toán của plugin hay bản thu của bạn."
    )
