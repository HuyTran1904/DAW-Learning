"""Export two independent offline forms. Only the private key names the methods."""
import argparse
import json
import os
from io import BytesIO
from pathlib import Path
import secrets

from tools import panel14

VERSIONS=("15.0","15.0.1")
FORMAT="paired-studio-v2"


def evidence(kind:str) -> tuple[str,str]:
    """Calibrated reference, same bytes in both offline app versions."""
    import mido
    import numpy as np
    import soundfile as sf
    from api.inspect14 import inspect
    from coach.focus15 import focus
    from coach.inspection14 import revision

    def ticks(offsets:tuple[int,...]) -> bytes:
        f=mido.MidiFile(type=0,ticks_per_beat=480)
        lane=f.add_track()
        last=0
        for bar,delay in enumerate(offsets):
            t=bar*1920+delay
            lane.append(mido.Message("note_on",note=42,time=t-last))
            lane.append(mido.Message("note_off",note=42,time=60))
            last=t+60
        stream=BytesIO()
        f.save(file=stream)
        return stream.getvalue()

    def tone(gain:float) -> bytes:
        stream=BytesIO()
        sf.write(stream,gain*np.sin(2*np.pi*500*np.arange(48000)/48000),48000,
                 format="WAV",subtype="PCM_16")
        return stream.getvalue()

    if kind=="hats":
        a,b=ticks((3,5,6)),ticks((7,10,32))
        question="MIDI 480 PPQ, nốt 42 ở ba ô lệch thêm 4, 5, 26 tick. Nên so ở đâu? Có cần căn hết không?"
        ext,style="mid","Trap"
    else:
        a,b=tone(.32),tone(.16)
        question=("WAV tổng R&B, B bằng nửa biên độ A. Có thể kết luận bè ít che giọng hơn không?"
                  if kind=="voices" else "WAV điệp khúc, B bằng nửa biên độ A. Sau cân RMS nên chọn bản nào?")
        ext,style="wav","R&B" if kind=="voices" else "Pop"
    data=inspect(a+b,len(a),ext,revision(a),True,None,None,None,None)
    card=focus(data,style,"mix","auto")
    return question,"\n".join(card[k] for k in ("method","measured","limit","hypothesis","action","check"))


def collect(path:Path) -> None:
    """Six PC15 anchors and six targeted situations per style. No learner data."""
    if os.getenv("GEMINI_API_KEY") or os.getenv("DAW_DISABLE_LOCAL_MODEL")!="1" or not os.getenv("DAW_RUN"):
        raise ValueError("offline only")
    from api.coaching import Question,coach
    from tools.panel15 import CASES,EXTRA,evaluate,kb
    kb.build(kb.DEFAULT)
    rows=[]
    prompts={
        "voices":(
            "Compressor phản ứng mạnh hơn ở chữ hát lớn là vì sao?",
            "Lúc giọng vào, cho kick đánh nhẹ hơn, còn hi hat thì mạnh hơn, giữ nhịp.",
            "Giữ velocity clap ở cuối câu, em chỉ muốn nó dài hơn.",
            "Bè che phụ âm cuối câu, em chỉ có bản tổng, làm sao kiểm tra?",
        ),
        "hats":(
            "Trong Piano roll, hạ lực snare, hihat thì tăng lên, giữ nguyên kick.",
            "Tăng lực kick, khoan giảm hi hat, đừng đổi độ dài nốt.",
            "Cho kick đánh mạnh hơn và clap nhẹ hơn, đừng đụng vào snare.",
            "Nốt sát lưới thì có bị Quantizer kéo hết không, Sensitivity để làm gì?",
        ),
        "hook":(
            "Điệp khúc cần clap mạnh hơn, kick nhẹ hơn, giữ nhịp.",
            "Tách hi hat khỏi clap ở Pattern điệp khúc, giữ vị trí cũ.",
            "Đừng tăng velocity snare, em muốn nó dài hơn ở đầu điệp khúc.",
            "Trong hook, tăng lực kick rồi giảm lực kick. Em nên làm gì trước?",
        ),
    }
    for kind,questions in prompts.items():
        for c in [c for c in [*CASES,*EXTRA] if c.kind==kind][::2]:
            rows.append([kind,c.prompt,evaluate(c,"guided",kb.DEFAULT)[0]])
        for question in questions:
            r=coach(Question(question=question,guided=True,daw="FL Studio"),root=kb.DEFAULT)
            rows.append([kind,question,"\n".join((r.summary,r.next_action,r.explanation,r.verify,*r.limitations))])
        rows.append([kind,*evidence(kind)])
        first="Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM"
        follow={"voices":"Tăng thêm 8 BPM, thôi đừng làm gì cả.",
                "hats":"Chuyển sang Mi thứ rồi giảm đi 4 BPM.",
                "hook":"Thử thêm 6 BPM, khoan, hủy toàn bộ."}[kind]
        start=coach(Question(question=first,guided=True,daw="FL Studio"),root=kb.DEFAULT)
        reply=coach(Question(question=follow,conversation=start.conversation,previous=start.topic,
                             guided=True,daw="FL Studio"),root=kb.DEFAULT)
        plan=reply.conversation and reply.conversation.composition
        state=f"Vòng sau lượt hỏi · {plan.key} {plan.mode}, {plan.bars} ô, {plan.tempo} BPM" if plan else "Không còn vòng."
        rows.append([kind,first+" → "+follow,"\n".join((reply.summary,reply.next_action,reply.verify,state))])
    if len(rows)!=36:
        raise ValueError("anchor set changed")
    panel14.dump(path,rows)


def export(folder:Path,seed:int|None=None) -> None:
    rows=[json.loads((folder.parent/(version+".json")).read_bytes()) for version in VERSIONS]
    if any(len(group)!=36 or any("15.0" in answer for _,_,answer in group) for group in rows):
        raise ValueError("unblinded / count")
    panel14.export(folder,*rows,versions=VERSIONS,fmt=FORMAT,
                   seed=secrets.randbits(64) if seed is None else seed)


def grade(folder:Path) -> dict:
    return panel14.grade(folder,versions=VERSIONS,fmt=FORMAT)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["collect","export","grade"])
    parser.add_argument("folder",type=Path)
    parser.add_argument("--seed",type=int)
    args=parser.parse_args()
    if args.action=="collect":
        collect(args.folder)
    elif args.action=="export":
        export(args.folder,args.seed)
    else:
        print(json.dumps(grade(args.folder)))
