"""Map the existing V1 first session to an editable, versioned form."""
from hashlib import sha256
import json
from pathlib import Path

from pydantic import Field

from coach import first_session as session
from coach.curriculum import BY_ID
from coach.history import database
from .classroom import Conflict, Model


class StarterProfile(Model):
    levels: list[str] = Field(min_length=4, max_length=4)
    genre: str = Field(max_length=300)
    gear: str = Field(max_length=300)
    short: str = Field(max_length=300)
    long: str = Field(max_length=300)
    minutes: int = Field(ge=1, le=240)
    target: str
    checked: list[str]
    reflection: str = Field(max_length=2000)


class StarterStep(Model):
    key: str
    title: str
    instruction: str


class StarterUpdate(Model):
    version: str
    profile: StarterProfile


class Starter(StarterUpdate):
    steps: list[StarterStep]
    choices: list[str]
    suggested: str
    reason: str


LEVEL_KEYS = ("theory", "piano", "daw", "voice")
TEXT_KEYS = ("genre", "gear", "short", "long", "reflection")


def revision(saved: dict[str, str]) -> str:
    return sha256(json.dumps(saved, sort_keys=True).encode()).hexdigest()


def read(saved: dict[str, str]) -> Starter:
    levels = [saved[k] if saved.get(k) in session.LEVELS else session.LEVELS[0]
              for k in LEVEL_KEYS]
    profile = StarterProfile(
        levels=levels, minutes=session.profile_minutes(saved.get("minutes", "")),
        target=saved["target"] if saved.get("target") in BY_ID else "",
        checked=[k for k, _, _ in session.STEPS if saved.get(k) == "1"],
        **{k: saved.get(k, "") for k in TEXT_KEYS},
    )
    suggested, reason = session.initial_goal(saved)
    return Starter(version=revision(saved), profile=profile, choices=list(session.LEVELS),
                   steps=[StarterStep(key=k, title=t, instruction=i) for k, t, i in session.STEPS],
                   suggested=suggested, reason=reason)


def update(path: Path, item: StarterUpdate) -> Starter:
    p = item.profile
    if (any(level not in session.LEVELS for level in p.levels)
            or (p.target and p.target not in BY_ID)
            or not set(p.checked) <= {k for k, _, _ in session.STEPS}
            or len(set(p.checked)) != len(p.checked)):
        raise ValueError
    fields = dict(zip(LEVEL_KEYS, p.levels, strict=True))
    fields.update({k: getattr(p, k) for k in TEXT_KEYS})
    fields.update(minutes=str(p.minutes), target=p.target)
    fields.update({k: "1" if k in p.checked else "0" for k, _, _ in session.STEPS})
    session.load_session(path)
    with database(path) as conn:
        conn.execute("BEGIN IMMEDIATE")
        saved = dict(conn.execute("SELECT key,value FROM first_session"))
        if revision(saved) != item.version:
            if all(saved.get(k) == v for k, v in fields.items()):
                return read(saved)
            raise Conflict
        conn.executemany("INSERT OR REPLACE INTO first_session(key,value) VALUES (?,?)", fields.items())
        return read(saved | fields)
