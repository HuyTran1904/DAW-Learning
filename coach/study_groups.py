"""Shared curriculum categories for study and coverage reporting."""
import json
from pathlib import Path

TARGETS = {
    "studio": ("FL Studio và MIDI",80),
    "theory": ("Nhạc lý và hòa âm",70),
    "rhythm": ("Nhịp, groove và pocket",60),
    "song": ("Giai điệu và sáng tác",45),
    "form": ("Bố cục",40),
    "design": ("Thiết kế âm thanh",35),
    "mix": ("Mixing",55),
    "master": ("Mastering",25),
    "vocal": ("Sản xuất giọng hát",35),
    "ear": ("Luyện tai",20),
    "style": ("Sản xuất theo thể loại",35),
}


def assignments() -> dict[str, str]:
    return json.loads(Path(__file__).with_suffix(".json").read_text("utf8"))
