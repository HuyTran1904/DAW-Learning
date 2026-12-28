"""Blinded PC14 and PC15 offline comparison. No network, scores or labels in forms."""
import argparse
import json
import os
from pathlib import Path
from tools import panel14 as panel
from tools.panel13 import CASES,EXTRA,Case,evaluate,kb


def collect(path:Path) -> None:
    kb.build(kb.DEFAULT)
    # Keep six shared anchors in each style, then six tests of changed behaviour.
    cases=[]
    for kind,questions in {
        "voices":[
            "Em chỉ có MIDI của bè, có biết LUFS giọng hát được không?",
            "Em muốn pan một insert bè qua phải trong mixer rồi nghe lại, bắt đầu ở đâu?",
            "Bè mới đàn bằng MIDI mà em quên bấm thu. Có cách nào lấy nốt vừa đánh không?",
            "Mình muốn thử hợp âm bằng Stamp trong Piano roll, làm sao đặt nốt?",
            "Em chưa muốn đổi lực đánh, chỉ rút ngắn nốt của bè ở Piano roll.",
            "Chỉ còn WAV của bè, đọc velocity từng nốt giúp em.",
        ],
        "hats":[
            "Tăng lực kick, giảm velocity hat, vẫn giữ tempo.",
            "Em chưa có Fruity Limiter. Làm sao nén bass theo kick?",
            "Dời riêng hi hat sang Pattern 2 nhưng clap phải ở lại Pattern 1.",
            "Hạ velocity hi hat nhưng khoan đụng vào độ dài.",
            "Tăng dần velocity snare còn giảm kick.",
            "Nốt hi-hat lệch có chủ ý. Giải thích phạm vi của Sensitivity trong Quantizer.",
        ],
        "hook":[
            "Lỡ Ctrl+A trong Piano roll, làm sao bỏ chọn mà giữ nốt điệp khúc?",
            "Câu đáp ở hook muốn đảo thứ tự, dùng Flip trong Piano roll thế nào?",
            "Muốn lưu lại nốt vừa đánh bằng MIDI vào Piano roll, làm sao?",
            "Pan một insert của hook trên Mixer qua trái thế nào?",
            "Ở điệp khúc đẩy lực đánh clap lên, hạ lực đánh snare.",
            "Chỉ có nốt MIDI của hook, tính RMS từ nốt thế nào?",
        ],
    }.items():
        anchors=[c for c in [*CASES,*EXTRA] if c.kind==kind]
        cases.extend(anchors[::2])
        cases.extend(Case(kind,prompt,"") for prompt in questions)
    assert len(cases)==36
    panel.dump(path,[[c.kind,c.prompt,evaluate(c,"guided",kb.DEFAULT)[0]] for c in cases])


def export(folder:Path) -> None:
    panel.export(folder,*[json.loads((folder.parent/f"{i}.json").read_bytes()) for i in (14,15)])


def grade(folder:Path) -> dict:
    # Retain the old grader's validation, blind format, threshold and tie rules.
    result=panel.grade(folder)
    scores=result["results"]
    result["results"]={"14":scores["13"],"15":scores["14"]}
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["collect","export","grade"])
    p.add_argument("path",type=Path)
    args=p.parse_args()
    if os.getenv("GEMINI_API_KEY") or os.getenv("DAW_DISABLE_LOCAL_MODEL")!="1" or not os.getenv("DAW_RUN"):
        raise SystemExit("offline only")
    if args.action=="collect":
        collect(args.path)
    elif args.action=="export":
        export(args.path)
    else:
        print(json.dumps(grade(args.path)))
