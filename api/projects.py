"""Read and save V1 portfolios, syllabi and delivery manifests."""
from dataclasses import asdict
from pathlib import Path

from coach import course,portfolio,delivery
from .classroom import Model,Conflict


class Profile(Model):
    kind: str
    status: str
    genre: str
    bpm: float | None
    musical_key: str
    objective: str
    references: str
    files: str
    reflection: str


class Entry(Model):
    project: str
    profile: Profile | None


class Update(Model):
    project: str
    profile: Profile
    expected: Profile | None


class Catalog(Model):
    kinds: list[str]
    statuses: list[str]
    items: list[Entry]


class Syllabus(Model):
    lesson: str
    skill: str
    resource: str
    due: str


class Receipt(Model):
    document: str
    differences: list[str]


class Description(Model):
    name: str
    project: str
    version: str
    credits: str
    sources: str
    reviewer: str
    document: str


def catalog(path: Path) -> Catalog:
    return Catalog(kinds=list(portfolio.TYPES),statuses=list(portfolio.STATUSES),
                   items=[Entry(project=p,profile=Profile(**asdict(v)) if v else None)
                          for p,v in portfolio.catalog(path).items()])


def update(path: Path,item: Update) -> Catalog:
    try:
        portfolio.save_profile(path,item.project,portfolio.Profile(**item.profile.model_dump()),
                               expected=portfolio.Profile(**item.expected.model_dump()) if item.expected else None,
                               require_match=True)
    except portfolio.StaleProfile as exc:
        raise Conflict from exc
    return catalog(path)


def syllabus(path: Path) -> list[Syllabus]:
    return [Syllabus(lesson=l,skill=s,resource=r,due=d) for l,s,r,d in course.mappings(path)]


def receipt(data: bytes,split: int) -> Receipt:
    if not 0<split<=65536:
        raise ValueError
    description=Description.model_validate_json(data[:split])
    asset=delivery.identify(description.name,data[split:])
    if description.document:
        _,issues=delivery.verify(asset,description.document.encode())
        return Receipt(document=description.document,differences=issues)
    manifest=delivery.manifest(asset,description.project,description.version,description.credits,
                               description.sources,description.reviewer)
    return Receipt(document=manifest.decode(),differences=[])
