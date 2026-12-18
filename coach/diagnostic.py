"""One representative knowledge question from each curriculum domain."""
from .curriculum import BY_ID
from .progress import LessonProgress


DOMAINS = {
    "keys": "Nhạc lý",
    "piano_triads": "Piano và keyboard",
    "signal_flow": "Sử dụng DAW",
    "groove": "Sản xuất âm nhạc",
    "vocal_comp": "Sản xuất vocal",
    "eq": "Mixing",
    "mastering": "Mastering",
    "sample_log": "Nguồn sample và credit",
}


def practice_start(skill: str, progress: dict[str, LessonProgress]) -> str:
    for parent in BY_ID[skill].prerequisites:
        if progress.get(parent, LessonProgress()).steps < 3:
            return practice_start(parent, progress)
    return skill
