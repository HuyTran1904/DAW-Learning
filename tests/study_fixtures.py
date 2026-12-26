"""Deterministic study logs shared by source and installed-package tests."""
from api.depth91 import lesson
from api.selfstudy import StudyLog, StudyAnswer, WaveProof


def sample(uid: str) -> StudyLog:
    course = lesson(uid)
    return StudyLog(unit=uid,version=91,brief=1,help=0,state="submitted",marker="đối chiếu",
        choice="own", reason="ca thử", result="tự khai",confidence="thử nghiệm",
        participant="scenario" if course.participation else "",
        product="fixture",files=[WaveProof(slot=k,digest=k.lower()*64,seconds=1,peak=.1,rate=44100,channels=2)
                                for k in course.required],
        ratings=[1 if i in {c.axis for c in course.criteria} else -1 for i in range(6)],
        context="giả thuyết",feedback="",timing="",independent=False,
        answers=[StudyAnswer(prompt=p,value="bằng chứng thử") for p in course.evidence])
