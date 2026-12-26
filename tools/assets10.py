"""Generate or verify metadata for procedural audio. No network or media access."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import subprocess

MANIFEST = Path("docs/v10/AUDIO_ASSETS.tsv")
TYPES = {".wav",".flac",".ogg",".oga",".mp3",".opus",".mid",".midi",".sf2",".sfz",".sf3",".aif",".aiff",".aac",".m4a",".webm",".rmi",".au",".flp",".dwp",".wv",".mp4"}
BANKS = (
    ("drums10", "padNames", 12, "Màng, mode và nhiễu"),
    ("drums10", "kits", 12, "Chọn biến thể pad"),
    ("voices10", "keyboards", 11, "Hài âm, búa và tắt dần"),
    ("voices10", "basses", 10, "Hài trầm và trượt nốt"),
    ("synth10", "patches", 14, "Dao động, lọc, LFO và ADSR"),
    ("vocal10", "vocalTasks", 15, "Xử lý WAV người học trong thẻ, không đóng gói giọng"),
    ("arrange10", "arrangements", 17, "Bài phối MIDI và 5 bè"),
    ("trials10", "trials", 22, "Bài nghe so sánh 2 giây"),
    ("contrasts10", "contrasts", 78, "Đối chiếu 120 BPM bằng phím, bass và pad"),
    ("legacyDrum", "legacyDrum", 1, "Đối chứng pad 9.1"),
    ("comparison10", "legacyKey", 1, "Đối chứng phím 9.1"),
)


def manifest() -> str:
    buf = StringIO()
    writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
    writer.writerow(["ID","Tên","Nguồn","Tác giả","Giấy phép","Ghi công","Phân phối","Hz","Xử lý","Byte nguồn LF","SHA256 nguồn LF"])
    for module, symbol, count, design in BANKS:
        source = Path("frontend/src") / f"{module}.ts"
        text = source.read_text(encoding="utf8")
        data = text.encode()
        if count == 1:
            names = [symbol]
        else:
            section = text.split(f"export const {symbol}",1)[1].split("\n]" if symbol=="padNames" else "\n}",1)[0]
            pattern = r'^  ("[^"]+"|\w+)' + (',' if symbol=="padNames" else ':')
            names = [s.strip('"') for s in re.findall(pattern,section,re.M)]
        if len(set(names)) != count or len(names) != count:
            raise ValueError(f"Check {symbol} and declarations: {len(names)}")
        for i,name in enumerate(names,1):
            writer.writerow([f"{symbol}-{i:02}",name,source.as_posix(),"DAW Learning",
                             "Mã nội bộ dự án","DAW Learning","Chưa cấp quyền phát hành riêng",
                             "22050" if symbol=="legacyDrum" else "48000" if symbol in {"trials","arrangements","vocalTasks","contrasts"} else "Theo bộ dựng",
                             design,len(data),sha256(data).hexdigest()])
    return buf.getvalue()


def validate() -> None:
    paths = subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"]).decode().split("\0")
    binaries = [name for name in paths if Path(name).suffix.lower() in TYPES]
    if binaries:
        raise ValueError(f"Review binary audio redistribution rights: {binaries}")
    if MANIFEST.read_text(encoding="utf8") != manifest():
        raise ValueError("Review DSP provenance, file hashes and permission before updating the manifest")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    if parser.parse_args().write:
        MANIFEST.write_text(manifest(),encoding="utf8",newline="\n")
    validate()
    print("Verified procedural source metadata. No standalone audio files in Git inventory.")
