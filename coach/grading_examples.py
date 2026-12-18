"""Build held-out synthetic evaluation cases without storing audio samples."""
import argparse
from functools import lru_cache
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pathlib import Path
import sqlite3

import numpy as np
import soundfile as sf

from .audio import analyze
from .grade_cases import digest, line, make_case, partition, validate
from .grading import RECHECK_SKILLS, Exercise, RUBRICS, grade, master_metrics
from .grading_library import index
from .history import snapshot
from .mono_check import mono_measurement

RATE = 16000


def patch_signal(skill: str, revised: bool) -> np.ndarray:
    t = np.arange(2*RATE)/RATE
    if skill == "selection":
        return .2*np.sin(2*np.pi*400*t) + (.2 if revised else .1)*np.sin(2*np.pi*2400*t)
    return .2*np.sin(2*np.pi*330*t)*np.where(t%1 < .2, 1., .25 if revised else .5)


def melody_sample(revised: bool) -> np.ndarray:
    t = np.arange(round(4.25*RATE))/RATE
    hz = np.where(t < 2, 220., 440. if revised else 440*2**(1/12))
    return .15*np.sin(2*np.pi*hz*t)*((t<2) | (t>=2.25))


def wav(signal: np.ndarray) -> bytes:
    buffer = BytesIO()
    sf.write(buffer, np.column_stack([signal,signal]), RATE, format="WAV", subtype="PCM_16")
    return buffer.getvalue()


def example(skill: str) -> tuple[Exercise, bytes, bytes, dict[str,bytes]]:
    t = np.arange(2*RATE)/RATE
    tone = np.sin(2*np.pi*220*t)
    if skill in ("selection", "design"):
        task = Exercise(skill, ["Synth-pop"], RUBRICS[skill], "Demo", aligned=True)
        a, b = patch_signal(skill, False), patch_signal(skill, True)
        return task, wav(a+.05*tone), wav(b+.05*tone), {"patch":wav(a)}
    if skill == "mixing":
        task = Exercise(skill, ["Synth-pop"], "Giữ bè đàn khi nghe mono", "Mix")
        center = .1*tone
        layer = .2*np.sin(2*np.pi*660*t)*((t>=.5)&(t<1))

        def render(polarity: int) -> bytes:
            buffer = BytesIO()
            sf.write(buffer, np.column_stack((center+layer, center+polarity*layer)),
                     RATE, format="WAV", subtype="PCM_16")
            return buffer.getvalue()

        return task, render(-1), render(1), {}
    if skill == "mastering":
        task = Exercise(skill, ["Dance-pop"], "So đỉnh mẫu và đỉnh nội suy", "Master")
        burst = np.sin(2*np.pi*(RATE/4)*t + np.pi/4)*np.exp(-((t-1.1)/.035)**2)
        bed = .1*tone*(abs(t-1.1)>.2)
        return task, wav(bed+1.12*burst), wav(bed+.8*burst), {}
    if skill == "melody":
        from .midi_reference import octave_example, midi_voices, melody
        voice, events = next(iter(midi_voices(octave_example()).items()))
        task = Exercise(skill, ["Ballad"], "Nghe bước nhảy quãng tám", "Demo", aligned=True,
                        notes=melody(events), midi_voice=voice.label())
        solo = melody_sample(False)
        backing = .04*np.sin(2*np.pi*110*np.arange(len(solo))/RATE)
        return task, wav(solo+backing), wav(melody_sample(True)+backing), {"solo":wav(solo)}
    if skill == "arrangement":
        task = Exercise(skill,["Pop ballad"],"Nhận ra chorus","Arrangement",sections=(0.,1.,1.,2.))
        return task,wav(tone*np.where(t<1,.1,.2)),wav(tone*np.where(t<1,.07,.2)),{}
    if skill == "pocket":
        task = Exercise(skill,["Pop R&B"],"Giữ cảm giác sau nhịp","Demo",bpm=120,origin=0.,aligned=True)
        pulse = .22*tone*((t-.03)%.5 < .05)
        backing = .03*np.sin(2*np.pi*330*t)
        return task,wav(pulse+backing),wav(.22*tone*((t-.01)%.5<.05)+backing),{"pulse":wav(pulse)}
    if skill == "vocal":
        task = Exercise(skill,["V-Pop"],"Nghe độ rõ khi thêm bè đôi","Mix",aligned=True)
        lead = .2*np.sin(2*np.pi*260*t)
        double = .1*np.sin(2*np.pi*262*t)*np.where((t>=.5)&(t<1),1.,.25)
        return task,wav(lead+double),wav(lead+.8*double),{"lead":wav(lead),"double":wav(double)}
    if skill == "voicing":
        task = Exercise(skill,["Pop ballad"],"So khoảng cách các bè đàn","Arrangement",aligned=True)
        def keys(middle: int) -> np.ndarray:
            return np.sum([.1*np.sin(2*np.pi*440*2**((n-69)/12)*t) for n in (60,middle,67)], axis=0)
        return task,wav(keys(64)+.04*tone),wav(keys(76)+.04*tone),{"keys":wav(keys(64))}
    if skill != "lowend":
        raise ValueError("Chưa có mẫu cho kỹ năng này.")
    task = Exercise(skill,["Melodic trap"],"Nghe attack kick trên đuôi 808","Mix",aligned=True)
    kick = .2*np.sin(2*np.pi*48*t)*((t>=.5)&(t<1))
    bass = .15*np.sin(2*np.pi*53*t)
    return task,wav(kick+bass),wav(kick+.8*bass),{"kick":wav(kick),"808":wav(bass)}


@lru_cache(maxsize=None)
def practice_files(skill: str) -> tuple[bytes, frozenset[str]]:
    task, a, b, stems = example(skill)
    files = {"A": a, "B": b, **stems, **{"B-"+k:v for k,v in revision_stems(skill).items()}}
    guide = {
        "arrangement": "Đặt verse từ 0 đến 1 giây và chorus từ 1 đến 2 giây.",
        "pocket": "Chọn 120 BPM, phách đầu ở 0 giây. Dùng pulse.wav làm bè phách đen.",
        "lowend": "Nạp kick.wav và 808.wav. Nghe đoạn từ 0,5 đến 1 giây.",
        "vocal": "Dùng lead.wav làm giọng chính và double.wav làm bè đôi. Hai âm sin chỉ mô phỏng mức âm.",
        "voicing": "Dùng keys.wav làm stem đàn, đặt mốc ở 0 giây. B nâng nốt giữa lên một quãng tám.",
        "melody": "Chọn reference.mid và solo.wav. Nghe nốt thứ hai từ 2,25 giây.",
        "mastering": "Chỉ dùng A.wav và B.wav. So đỉnh mẫu với đỉnh nội suy quanh 1,1 giây ở mức nghe nhỏ.",
        "selection": "Nạp patch.wav, đặt mốc 0 giây. B tăng mức họa âm 2,4 kHz.",
        "design": "Nạp patch.wav, đặt mốc 0 giây. B giảm mức đuôi nốt sau 200 ms.",
        "mixing": "Ở 0,5–1 giây, nghe bè cao khi chuyển sang mono. B đổi cực tính bè cao ở kênh phải.",
    }[skill]
    if skill in RECHECK_SKILLS:
        guide += " Khi đo lại B, dùng các stem có tiền tố B-."
    stem_note = "Các stem cùng mốc với A. " if stems else ""
    instructions = (f"{RUBRICS[skill]} · {task.genres[0]}\nMở A.wav trong Chấm bài sản xuất. {guide}\n"
                    f"{stem_note}Nạp B.wav, xác nhận cùng mốc rồi so A/B. "
                    "Đây là tín hiệu tổng hợp để kiểm tra thao tác. Ghi khác biệt và thử lại với bản thu của bạn.")
    output = BytesIO()
    with ZipFile(output, "w") as archive:
        if skill == "melody":
            from .midi_reference import octave_example
            archive.writestr(ZipInfo("reference.mid"), octave_example())
        for name, data in files.items():
            archive.writestr(ZipInfo(name+".wav"), data, compress_type=ZIP_DEFLATED)
        archive.writestr(ZipInfo("Huong-dan.txt"), instructions.encode("utf-8-sig"))
    return output.getvalue(), frozenset(map(digest, files.values()))


def contains_example(hashes: set[str]) -> bool:
    return any(hashes & practice_files(skill)[1] for skill in RUBRICS)


def revision_stems(skill: str) -> dict[str, bytes]:
    if skill == "pocket":
        t = np.arange(2*RATE)/RATE
        return {"pulse": wav(.22*np.sin(2*np.pi*220*t)*((t-.01)%.5<.05))}
    if skill in ("selection", "design"):
        return {"patch": wav(patch_signal(skill, True))}
    if skill == "melody":
        return {"solo": wav(melody_sample(True))}
    t = np.arange(2*RATE)/RATE
    if skill == "lowend":
        return {"kick": wav(.2*np.sin(2*np.pi*48*t)*((t>=.5)&(t<1))),
                "808": wav(.12*np.sin(2*np.pi*53*t))}
    if skill == "voicing":
        return {"keys": wav(np.sum([.1*np.sin(2*np.pi*440*2**((n-69)/12)*t) for n in (60,76,67)], axis=0))}
    if skill == "vocal":
        return {"lead": wav(.2*np.sin(2*np.pi*260*t)),
                "double": wav(.08*np.sin(2*np.pi*262*t)*np.where((t>=.5)&(t<1),1.,.25))}
    return {}


def examples(conn: sqlite3.Connection) -> list[dict]:
    index(conn)
    cases = []
    for skill in RUBRICS:
        task, a, b, stems = example(skill)
        task.stems = {role: analyze(data) for role,data in stems.items()}
        work = next(name for i in range(1000) if partition(name := f"fixture-v1-{skill}-{i}") == "test")
        mix = analyze(a)
        assets = {"mix":digest(a),**{role:digest(data) for role,data in stems.items()}}
        if skill == "melody":
            from .midi_reference import octave_example
            assets["midi"] = digest(octave_example())
        second = analyze(b)
        revision = dict(sha256=digest(b),measurements=snapshot(second),aligned=True)
        if skill == "mastering":
            revision["measurements"].update(master_metrics(second))
        for take in (("context",) if skill in ("mastering","mixing") else ("context","mix-only")):
            if take == "mix-only":
                task.stems = {}
                task.notes = []
                task.sections = ()
                task.origin = None
                task.aligned = False
                assets = {"mix": digest(a)}
            result = grade(conn,mix,task)
            if skill == "mixing":
                revision["measurements"]["mono_check"] = mono_measurement(second, result["window_s"])
            cases.append(make_case(work,work,take,task,result,assets,revision,"","synthetic"))
    # A known negative: same bass band, but the two tracks play at different times.
    t = np.arange(2*RATE)/RATE
    kick = .12*np.sin(2*np.pi*51*t)*(t<.75)
    bass = .18*np.sin(2*np.pi*55*t)*(t>=1)
    stems = {"kick":wav(kick),"808":wav(bass)}
    a = wav(kick+bass)
    task = Exercise("lowend",["Melodic trap"],"Giữ khoảng trống giữa các bè","Mix",aligned=True,
                    stems={k:analyze(v) for k,v in stems.items()})
    work = next(name for i in range(1000) if partition(name := f"fixture-v1-separated-{i}") == "test")
    assets = {"mix":digest(a),**{k:digest(v) for k,v in stems.items()}}
    cases.append(make_case(work,work,"separated",task,grade(conn,analyze(a),task),assets,None,"","synthetic"))
    validate(cases)
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    conn = sqlite3.connect(":memory:")
    try:
        cases = examples(conn)
        with args.out.open("x",encoding="utf-8") as file:
            file.writelines(line(case)+"\n" for case in cases)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
