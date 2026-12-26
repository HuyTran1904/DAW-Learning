"""Static inventory plus per-lesson verification. Does not certify listening quality."""
from pathlib import Path
import re
import csv
import subprocess
import ast
import hashlib
from collections import Counter

from api.depth91 import check_graph, ids, lesson
from api.selfstudy import catalog

DOC = Path("docs/v10")
AUDIO = re.compile(
    r"\b(?:np\.(?:sin|cos|sinc)|sf\.(?:read|write|SoundFile)|wave\.open|st\.audio|"
    r"AudioContext|AudioBuffer|OfflineAudioContext|new Audio|decodeAudioData|"
    r"createOscillator|createBufferSource|createMediaElementSource|wav_pair|"
    r"starter_audio|usePlayer|playAudio|audioBytes|mido\.MidiFile|"
    r"render|voice\(|arrange\(|vocalPair\(|[a-zA-Z_]*(?:listen|tone|synth|wav|pcm|audio|preview|sample|midi|drum)[a-zA-Z_]*\s*\()"
    r"|<audio|\.play\(|audio/wav|\.wav\b|\.mid\b", re.I)
RATES = re.compile(r"(?<!\d)(?:8_?000|12_?000|11_?025|16_?000|22_?050|24_?000|32_?000|44_?100|48_?000|96_?000)(?!\d)")


def inventory() -> None:
    files = subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"]).decode().split("\0")
    rows = []
    for name in sorted(set(files)):
        path = Path(name)
        if path.suffix not in (".ts",".tsx",".js",".py",".html",".mjs",".cjs") or not path.is_file():
            continue
        if name == "tools/audit10.py":
            continue
        source = path.read_text("utf-8-sig")
        lines = source.splitlines()
        hits = [i for i,line in enumerate(lines,1) if AUDIO.search(line)]
        if not hits and path.stem not in ("Studio","playback","lab_audio","partsWorker","SelfStudy"):
            continue
        test = name.startswith(("tests/","tools/","frontend/e2e/","frontend/scripts/")) or ".test." in name
        direct = re.search(r"np\.sin|Math\.sin|sf\.write|createOscillator|createBufferSource|renderBuses",source)
        mode = "Dựng hoặc kết xuất" if direct else "Đọc, chuyển tiếp hoặc phát"
        if test:
            mode = "Kiểm thử / công cụ"
        names = []
        if path.suffix == ".py":
            for f in ast.walk(ast.parse(source)):
                if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)) and any(f.lineno<=i<=(f.end_lineno or f.lineno) for i in hits):
                    names.append(f.name)
        rate = ", ".join(sorted({r.replace("_","") for r in RATES.findall(source)})) or "theo nguồn"
        purpose = "QA" if test else "React" if name.startswith("frontend") else "API" if name.startswith("api/") else "DSP / Streamlit"
        upgraded = {"deck", "Studio", "audio", "drums10", "voices10", "synth10", "GuideLab",
                    "comparison10","Arranger","arrange10","SoundLab","trials10","vocal10","VoiceLab",
                    "partsWorker","pcm10","contrasts10","ContrastLab10","WaveDesk10","wavWindow10","SyncedPlayer","song","playbackFocus","KitPicker","StudyMedia"}
        measured = {"lesson_audio","mix_examples","ear_training","lab_audio"}
        if test:
            decision="Dữ liệu kiểm tra hoặc công cụ, không dùng làm mẫu nghe"
        elif path.stem in upgraded and name.startswith("frontend/src/"):
            decision="Nâng cấp · kiểm lại PCM và vòng đời"
        elif path.stem in measured:
            decision="Giữ đối chứng · xem REFERENCE_AUDIO.tsv"
        elif path.stem in {"vocal_comp","fl_vocal_listening","vocal_comp_ui"}:
            decision="Giữ mô phỏng · chờ giọng thu có quyền"
        elif path.stem in {"legacyDrum","ear_mixing","ear_practice","interference","spectrum91",
                            "starter_project","daily","arrangement_listening","synth_lab","midi_listening"}:
            decision="Giữ tham chiếu thí nghiệm và lịch sử"
        elif path.stem in {"bass_pitch","keyboard_practice","keyboard_touch","midi_context","midi_reference",
                            "reference","mono_check","version_notes","version_pair","stem_loop","Compare",
                            "StudioReview","ab_player","analyzer_ui","rhythm_preview"}:
            decision="Giữ dữ liệu nguồn và mốc đo, không thay mẫu"
        elif path.stem in {"fl_listening","fl_mix_listening","fl_rhythm_listening","harmony_listening",
                            "mix_coach","practice_score"}:
            decision="Giữ biến nghe A/B cùng lịch nguồn, đối chiếu REFERENCE_AUDIO"
        elif path.stem in {"rhythm_example","groove_drill","beat_lab","cadence_lab","counterpoint",
                            "minor_cadence","inversion","written_pitch","imitation"}:
            decision="Giữ đồng hồ MIDI hoặc quan hệ cao độ để dạy và chấm"
        elif path.stem in {"delivery","model_check","grading_ui","grading_examples"}:
            decision="Giữ tín hiệu kiểm tra có đáp án, không dùng làm nhạc mẫu"
        else:
            decision="Chờ phân loại từng đầu ra" if direct else "Rà liên kết và tệp đầu vào"
        rows.append([path.stem,name,mode,purpose,rate,", ".join(names),",".join(map(str,hits)),decision])
    with (DOC/"AUDIO_PATHS.tsv").open("w",encoding="utf8",newline="") as f:
        out = csv.writer(f,delimiter="\t",lineterminator="\n")
        out.writerow(["Module","Đường dẫn","Dấu hiệu","Lớp","Hz có thể có trong nguồn","Hàm liên quan","Dòng","Trạng thái rà"])
        out.writerows(rows)
    print("Audio candidates",Counter(r[3] for r in rows))


def curriculum() -> None:
    units = catalog()
    check_graph(set(units))
    assert len(units)==350 and set(units)==ids()
    target = DOC/"LESSON_AUDIT.tsv"
    old = {}
    if target.exists():
        with target.open(encoding="utf8") as f:
            old = {row[0]:row for row in list(csv.reader(f,delimiter="\t"))[1:]}
        assert set(old)==ids()
    rows = []
    ordered = list(units)
    for i,(key,unit) in enumerate(units.items()):
        d=lesson(key)
        assert d.assignment!=d.vary and d.recall!=d.week
        assert all(x.check and x.undo and x.action for x in d.steps)
        assert d.input and d.alternative and d.limit and d.source and d.criteria and d.problems
        assert unit.prior==(ordered[i-1] if i else ""), key
        assert unit.listen and unit.goal and unit.minutes==sum(d.minutes[:2]), key
        assert all(len(set(c.levels))==4 for c in d.criteria), key
        assert all(len({p.sign,p.test,p.remedy})==3 for p in d.problems), key
        assert len({s.action for s in d.steps})==len(d.steps),key
        assert len(set(d.principles))==len(d.principles),key
        assert set(d.evidence) and d.recheck and d.marker and d.checkpoint, key
        digest=hashlib.sha256((unit.model_dump_json()+d.model_dump_json()).encode()).hexdigest()
        prior = old.get(key,[])
        if len(prior)>17 and prior[17]!=digest:
            raise ValueError(f"{key} changed. Review the row and archive prior validation before regenerating.")
        status=prior[8:17] or ["Cấu trúc, tự rà 9.1","Chưa","Chưa","Chưa","Chưa","Chưa","","",""]
        if status[5]=="Chưa":
            status[5]="Kiểm cấu trúc, trùng lặp và liên kết"
        if d.media=="none" and status[1]=="Chưa":
            status[1]="Không yêu cầu WAV"
        nxt=ordered[i+1] if i+1<len(ordered) else ""
        evidence=[digest,unit.prior,nxt,unit.listen,d.alternative,d.output,d.checkpoint,d.recheck,
                  len(d.steps),len(d.problems),len(d.evidence),", ".join(c.title for c in d.criteria),
                  d.recall,d.week,d.onward,d.source]
        rows.append([key,unit.goal,",".join(x.id for x in d.prerequisites),"/".join(map(str,d.minutes)),
                     d.media,d.measure or "—",d.review,d.limit,*status,*evidence])
    with target.open("w",encoding="utf8",newline="") as f:
        out=csv.writer(f,delimiter="\t",lineterminator="\n")
        out.writerow(["ID","Mục tiêu","Nền","Phút","WAV","Đo","Ghi chú 9.1","Giới hạn","Rà nội dung","Rà âm","Nâng âm","Rà UI","Tương tác","Test 10","FL","Giáo viên","Học viên","SHA256","Trước","Sau","Đích nghe","Thay thiết bị","Đầu ra","Mốc kiểm","Cách thử lại","Bước","Chẩn đoán","Bằng chứng","Tiêu chí","Ôn 48h","Ôn 7 ngày","Liên hệ tiếp","Nguồn"])
        out.writerows(rows)
    print("Lessons",len(rows),Counter(r[4] for r in rows))


if __name__=="__main__":
    inventory()
    curriculum()
