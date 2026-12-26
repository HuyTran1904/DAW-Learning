"""Versioned self-study lessons. No inference, file access based on catalog IDs only."""
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import Field, StringConstraints, model_validator

from coach import curriculum
from .classroom import Model

ROOT = Path(curriculum.__file__).with_name("depth91")
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Duration = Annotated[int, Field(gt=0)]


class Foundation(Model):
    id: Text
    kind: Literal["Cần thao tác", "Nên biết", "Đọc thêm"]
    why: Text


class PracticeStep(Model):
    action: Text
    check: Text
    undo: Text


class Diagnosis(Model):
    sign: Text
    test: Text
    remedy: Text


class StudyCriterion(Model):
    axis: int = Field(ge=0, le=5)
    title: Text
    levels: list[Text] = Field(min_length=4, max_length=4)


class DeepLesson(Model):
    id: Text
    version: Literal[91]
    problem: Text
    input: Text
    alternative: Text
    minutes: list[Duration] = Field(min_length=3, max_length=3)
    prerequisites: list[Foundation]
    predict: Text
    explain: Text
    principles: list[Text] = Field(min_length=2)
    example: Text
    exception: Text
    steps: list[PracticeStep] = Field(min_length=2)
    checkpoint: Text
    compare: Text
    vary: Text
    problems: list[Diagnosis] = Field(min_length=2)
    hints: list[Text] = Field(min_length=3, max_length=3)
    assignment: Text
    output: Text
    evidence: list[Text] = Field(min_length=1, max_length=8)
    marker: Text
    objective: Text | None = None
    creation: Text | None = None
    participation: bool = False
    measure: Literal["keys", "spectrum", "abx", "stereo", "levels", "manifest"] | None = None
    required: list[Literal["A", "B", "C"]]
    media: Literal["none", "single", "pair", "triple", "revision", "optional", "experiment"]
    limit: Text
    recheck: Text
    criteria: list[StudyCriterion] = Field(min_length=2, max_length=5)
    recall: Text
    week: Text
    onward: Text
    source: Text
    review: Text

    @model_validator(mode="after")
    def coherent(self) -> Self:
        if len({c.axis for c in self.criteria}) != len(self.criteria):
            raise ValueError("duplicate axis")
        if len(set(self.hints)) != 3 or len({self.assignment, self.recall, self.week}) != 3:
            raise ValueError("repeated challenge")
        if self.required != {"single":["A"], "pair":["A","B"], "triple":["A","B","C"], "revision":["A","B"]}.get(self.media, []):
            raise ValueError("inconsistent WAV policy")
        if len(set(self.evidence)) != len(self.evidence):
            raise ValueError("duplicate field")
        return self


@lru_cache
def ids() -> frozenset[str]:
    return frozenset(p.stem for p in ROOT.glob("*.json"))


@lru_cache
def lesson(uid: str) -> DeepLesson:
    if uid not in ids():
        raise KeyError(uid)
    data = DeepLesson.model_validate_json((ROOT / (uid + ".json")).read_bytes())
    if data.id != uid:
        raise ValueError(uid)
    return data


def check_graph(all_ids: set[str]) -> None:
    done: set[str] = set()
    def visit(uid: str, path: set[str]) -> None:
        if uid in path or uid not in all_ids:
            raise ValueError(f"Invalid prerequisite {uid} in {path}")
        if uid in done or uid not in ids():
            return
        for p in lesson(uid).prerequisites:
            visit(p.id, path | {uid})
        done.add(uid)
    for uid in ids():
        visit(uid, set())
