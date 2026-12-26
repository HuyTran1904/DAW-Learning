"""Tiny local measurement controls, never mix with submissions or training."""
from io import BytesIO
from pathlib import Path
import os

import mido
import numpy as np
from scipy.io import wavfile
from coach.lab_audio import example
from coach.practice_score import wav_pair
from coach.studio_review import grid
from .corpus53 import ROOT, save


def controls(folder: Path) -> list[dict]:
    if not folder.resolve().is_relative_to(ROOT):
        raise ValueError("isolated directory required")
    folder.mkdir(parents=True,exist_ok=False)
    outcomes=[]
    for pair,reason,limit in (
        ("pocket","Dịch bass 25 ms, giữ kick và hat","Độ trễ đều có thể tạo cảm giác thả lỏng."),
        ("hat","Giảm lực hat chẵn, giữ thời điểm","Cách nhấn khác nhau không đồng nghĩa sai nhịp."),
        ("nine","Thêm E trên Dm7","Nốt màu phải được nghe với giai điệu.")):
        scores=[example(pair,change) for change in (False,True)]
        waves=wav_pair(*scores)
        readings=[]
        for label,score,wave in zip("AB",scores,waves,strict=True):
            raw=score.midi()
            midi=mido.MidiFile(file=BytesIO(raw))
            rate,data=wavfile.read(BytesIO(wave))
            if abs(midi.length-len(data)/rate)>1/rate or not 0<np.max(np.abs(data))<=.901:
                raise ValueError("audio/MIDI mismatch")
            notes=[e for e in midi.tracks[0] if e.type=="note_on" and e.velocity]
            if pair=="pocket":
                values=[x.delta for x in grid(raw,38,2,0,0) if x.time<1]
                # Bass and drum track share 38 on some scores. Compare the first attack.
                measured=values[0]
                expected=25 if label=="B" else 0
                unit="ms"
            elif pair=="hat":
                hits=[e.velocity for e in notes if e.note==42]
                measured=sum(hits[1::2])/8
                expected=42 if label=="B" else 89
                unit="velocity"
            else:
                measured=max(e.note for e in notes)
                expected=64 if label=="B" else 60
                unit="MIDI"
            if abs(measured-expected)>.001:
                raise ValueError("control mismatch")
            (folder/f"{pair}-{label}.mid").write_bytes(raw)
            (folder/f"{pair}-{label}.wav").write_bytes(wave)
            readings.append(dict(version=label,unit=unit,expected=expected,measured=round(measured,4),
                                 seconds=midi.length,rms=float(np.sqrt(np.mean(data**2)))))
        outcomes.append(dict(source="synthetic-control",pair=pair,reason=reason,limit=limit,
                         repeat="So A và B cùng mốc ở mức nghe nhỏ, đảo thứ tự.",readings=readings))
    save(folder/"controls.json",outcomes)
    return outcomes


if __name__=="__main__":
    print(len(controls(Path(os.environ["DAW_RUN"])/"controls")),"verified pairs")
