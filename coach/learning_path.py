"""Build the prerequisite path for an explicitly selected learning goal."""
from .curriculum import BY_ID


def learning_path(target: str) -> tuple[str, ...]:
    if target not in BY_ID:
        return ()
    ordered: list[str] = []
    seen: set[str] = set()

    def visit(skill: str) -> None:
        if skill in seen:
            return
        seen.add(skill)
        for parent in BY_ID[skill].prerequisites:
            visit(parent)
        ordered.append(skill)

    visit(target)
    return tuple(ordered)
