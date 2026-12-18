"""Manual local regression with generated audio. No learner data or external service."""
from coach.analyzer_questions import candidates, explain, resolve
from coach.audio import analyze
from coach.lesson_audio import lesson_demo
from coach.tutor import LocalOllama, answers, measurements


CASES = (
    ("Mau nay co bi clipping khong?", "Peak và clipping"),
    ("Peak bản thu là bao nhiêu?", "Peak và clipping"),
    ("Mức LUFS là bao nhiêu?", "Loudness"),
    ("Dải tần nào nhiều năng lượng nhất?", "Phân bố phổ"),
    ("Tôi cần luyện bài tập gì?", "Bài tập và kiểm chứng"),
    ("Đánh giá kỹ thuật thanh nhạc của tôi", None),
    ("Hợp âm trong bản này là gì?", None),
)


def main() -> None:
    report = analyze(lesson_demo("gain"))
    facts = measurements(report)
    provider = LocalOllama(cpu_only=True)
    raw = checked = 0
    for query, expected in CASES:
        prediction = provider.route("qwen2.5:0.5b", query, facts, list(answers(report)))
        raw += prediction == expected
        options = candidates(query)
        selected = provider.route("qwen2.5:0.5b", query, facts, list(options)) if options else None
        topics = resolve(query, selected).topics
        if topics:
            assert explain(report, topics[0])
        checked += topics == ((expected,) if expected else ())
        print(query, "·", prediction, "→", topics)
    print(f"Raw {raw}/{len(CASES)} · with evidence gate {checked}/{len(CASES)}")
    if checked != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
