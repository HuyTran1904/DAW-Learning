"""Comparable readings and conclusions belong to the local grader."""
from typing import Literal
from math import isclose
from pydantic import BaseModel, ConfigDict, model_validator

Rule = Literal["target","range","higher","lower","describe"]
Direction = Literal["closer","farther","equal","unknown"]
LABELS = {"closer":"gần đích hơn", "farther":"xa đích hơn", "equal":"tương đương theo tiêu chí",
          "unknown":"chưa đủ cơ sở so sánh"}


class MetricPair(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)
    id: str
    finding: str
    region: str
    revision: str
    criterion: str
    unit: str
    a: float
    b: float | None = None
    rule: Rule = "describe"
    target: float | None = None
    upper: float | None = None

    @model_validator(mode="after")
    def check(self) -> "MetricPair":
        if self.rule in {"target","range"} and self.target is None:
            raise ValueError("target")
        if self.rule=="range" and (self.upper is None or self.upper < self.target):
            raise ValueError("interval")
        return self

    def direction(self, *, revision: str, unit: str, aligned: bool = True) -> Direction:
        if (not aligned or not self.region or not revision or revision!=self.revision
                or not unit or unit!=self.unit or self.b is None or self.rule=="describe"):
            return "unknown"
        def distance(v: float) -> float:
            if self.rule=="higher":
                return -v
            if self.rule=="lower":
                return v
            assert self.target is not None
            if self.rule=="range":
                assert self.upper is not None
                return max(0., self.target-v, v-self.upper)
            return abs(v-self.target)
        left,right=distance(self.a),distance(self.b)
        if isclose(left,right,abs_tol=1e-9):
            return "equal"
        return "closer" if right<left else "farther"

    def describe(self, revision: str) -> str:
        if revision!=self.revision:
            raise ValueError("revision")
        verdict=LABELS[self.direction(revision=revision,unit=self.unit)]
        first=f"{self.finding} · {self.region} · A {self.a:+g} {self.unit}"
        return first+(" · chưa có B" if self.b is None else f", B {self.b:+g} {self.unit} · B {verdict}")
