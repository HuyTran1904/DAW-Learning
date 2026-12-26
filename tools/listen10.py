"""Audit local reference DSP without retaining audio, answers or learner files."""
import csv
from io import BytesIO
from pathlib import Path
from typing import Iterator

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import resample_poly

from coach import ear_training, lesson_audio, mix_examples, practice_score, lab_audio
from coach import fl_vocal_listening, arrangement_listening, midi_listening


def references() -> Iterator[tuple[str, str, str, str, str, int, np.ndarray]]:
    for key, guide in sorted(lesson_audio.GUIDES.items()):
        group = ("giọng mô phỏng" if key in lesson_audio.VOCAL_GUIDES else
                 "nốt và hợp âm" if key in lesson_audio.SCORES else "tín hiệu kiểm")
        pcm, rate = sf.read(BytesIO(lesson_audio.lesson_demo(key)))
        yield "lesson_audio",key,"AB",group,guide,rate,pcm
    for key, lesson in sorted(mix_examples.LESSONS.items()):
        group = ("giọng mô phỏng" if key in fl_vocal_listening.CUES else
                 "trống, bass, đàn" if key in arrangement_listening.CUES else
                 "MIDI" if key in midi_listening.CUES else "cặp tổng hợp")
        for tag,pcm in zip("AB",mix_examples.render(key),strict=True):
            yield "mix_examples",key,tag,group,lesson.prompt,mix_examples.RATE,pcm
    for topic in ear_training.TOPICS:
        for level in range(3):
            trial = ear_training.make_trial(topic,0,level)
            for tag,blob in zip("AB",trial.wav_pair(),strict=True):
                pcm,rate=sf.read(BytesIO(blob))
                yield "ear_training",f"{topic} L{level+1}",tag,"thử nghe",topic,rate,pcm
    for key, (_,_,_,guide) in lab_audio.STUDIES.items():
        pair=practice_score.wav_pair(lab_audio.example(key,False),lab_audio.example(key,True))
        for tag,blob in zip("AB",pair,strict=True):
            pcm,rate=sf.read(BytesIO(blob))
            yield "lab_audio",key,tag,"MIDI dựng từ lịch nốt",guide,rate,pcm


def measure(pcm: np.ndarray, rate: int) -> list[str]:
    signal=np.asarray(pcm,dtype=np.float64)
    if signal.ndim==1:
        signal=signal[:,None]
    if signal.ndim!=2 or signal.shape[1] not in (1,2) or not np.isfinite(signal).all():
        raise ValueError("shape or invalid PCM")
    peak=np.max(abs(signal))
    rms=np.sqrt(np.mean(signal**2))
    dc=np.max(abs(signal.mean(axis=0)))
    interpolated=np.max(abs(resample_poly(signal,4,1,axis=0)))
    loud=pyln.Meter(rate).integrated_loudness(signal)
    flags=[]
    if peak>=1:
        flags.append("rail")
    if interpolated>=1:
        flags.append("interpolated")
    if rms<1e-6:
        flags.append("silent")
    if dc>.01:
        flags.append("dc")
    return [str(rate),str(signal.shape[1]),f"{len(signal)/rate:.5f}",f"{peak:.6f}",f"{rms:.6f}",
            f"{dc:.6f}",f"{loud:.2f}",f"{interpolated:.6f}",",".join(flags) or "—"]


def audit() -> None:
    rows=[]
    for name,key,tag,group,guide,rate,pcm in references():
        values=measure(pcm,rate)
        rows.append([f"{name}/{key}/{tag}",name,"coach/"+name+".py",group,"DSP/PCM",*values,
                     guide,"Chỉ đo đầu ra mặc định, chưa xác nhận bằng tai",
                     "Giữ làm đối chứng, so bằng cùng đầu vào và mốc","Giữ có chủ đích"])
    target=Path("docs/v10/REFERENCE_AUDIO.tsv")
    with target.open("w",encoding="utf8",newline="") as file:
        out=csv.writer(file,delimiter="\t",lineterminator="\n")
        out.writerow(["ID","Tính năng","Nguồn","Loại","Phương pháp","Hz","Kênh","Giây","Đỉnh","RMS","DC",
                      "LUFS-I","Đỉnh nội suy 4×","Cần xem","Mục tiêu","Giới hạn","Chiến lược","Quyết định"])
        out.writerows(rows)
    warnings=[(r[0],r[13]) for r in rows if r[13]!="—"]
    print(len(rows),"signals",len(warnings),"flags",warnings[:12])
    if warnings or len(rows)<608:
        raise ValueError("Inspect reference changes before accepting the update")


if __name__=="__main__":
    audit()
