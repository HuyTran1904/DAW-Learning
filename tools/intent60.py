"""Check proposed edits against a typed prior, never reuse post-edit information as input."""
from api.turn36 import Composition
from coach.decisions58 import Decision,interpret,verify


def check_intent(before: dict,request: str,answer: str) -> None:
    state=Composition.model_validate(before).model_dump()
    if state!=before:
        raise ValueError("incomplete state")
    decision=Decision.model_validate_json(answer)
    rule=interpret(request,state)
    verify(request,state,decision,rule)
    if decision.ambiguous!=rule.ambiguous or decision.action!=rule.action:
        raise ValueError("proposal requires manual correction")
