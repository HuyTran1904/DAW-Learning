import pytest

pytest.importorskip("fastapi")
from api.review import Submission, review
from test_music35 import smf
from test_review_history35 import beat


def chord_file(chords: list[list[int]]) -> bytes:
    return smf([(i*480+dt,act,n,0) for i,c in enumerate(chords)
                for dt,act in [(0,"on"),(360,"off")] for n in c])


def test_key_is_explicit_and_parallel_minor_is_only_a_candidate() -> None:
    raw=chord_file([[53,57,60],[53,56,60],[48,52,55]])
    neutral=review(Submission(kind="voicing"),raw)
    assert not any("iv" in label for label in neutral.chords)
    result=review(Submission(kind="voicing",key="C major"),raw)
    assert result.chords[0].endswith("IV")
    assert "iv" in result.chords[1] and "có thể mượn" in result.chords[1]
    assert " · bậc I · " in result.chords[2]
    assert "0.50 s" in result.findings[0].evidence
    assert "0 → -5" in result.findings[1].evidence
    assert result.metric and result.metric.target!=neutral.metric.target
    with pytest.raises(ValueError):
        Submission(kind="voicing",key="unknown")


def test_unusual_voicing_and_minor_dominant() -> None:
    result=review(Submission(kind="voicing",key="A minor"),
                  chord_file([[52,56,59,62],[45,48,52],[52,55,60],[48,52,55,57]]))
    assert "V7" in result.chords[0] and "âm dẫn" in result.chords[0]
    assert "C/E" in result.chords[2] and "III" in result.chords[2]
    assert "hoặc" in result.chords[3] and "bậc" not in result.chords[3]


def test_offbeat_and_velocity_are_evidence_not_a_genre_grade() -> None:
    raw=smf([(i*240+24+dt,act,36,0) for i in range(8) for dt,act in [(0,"on"),(30,"off")]])
    answers=[review(Submission(kind="groove",genre=g,delay=25.),raw) for g in ["Trap","R&B","Modern Pop"]]
    assert len({a.listen for a in answers})==3
    for a in answers:
        assert a.findings==answers[0].findings and a.metric and a.metric.value==0
        assert "4/8" in a.findings[0].evidence
        assert "80" in a.findings[1].evidence
        assert all(x.check and x.limit and x.evidence for x in a.findings)
        assert a.criteria and not any("sai" in item.title for item in a.criteria)
    assert not review(Submission(kind="groove"),beat(0,1)).findings


def test_motif_matches_transposed_contour_and_relative_rhythm() -> None:
    from coach.music_readings import melodic_readings
    notes=[(t,t+.2,p) for t,p in zip([0,.5,1,2,2.25,2.5],[60,64,62,62,66,64])]
    rows=melodic_readings(notes)
    assert any("2.000" in r.evidence and "+2" in r.evidence and "mô-típ" in r.title for r in rows)
    notes[-1]=(3.,3.2,64)
    assert not any("mô-típ" in r.title for r in melodic_readings(notes))
    assert not melodic_readings(notes[:1])


def test_scale_readings_transpose_and_ignore_restrikes() -> None:
    from coach.music_readings import degree, harmony_readings
    from coach.studio_review import PITCHES
    for root,name in enumerate(PITCHES):
        assert degree((root+4,root+7,root+12),name+" major").endswith(" I")
        assert degree((root,root+3,root+7),name+" minor").endswith(" i")
    series=[(0.,(48,52,55)),(.4,(48,52,55)),(1.,(53,57,60))]
    assert "1.00 s" in harmony_readings(series)[0].evidence
    assert not harmony_readings(series[:2])


def test_criteria_for_mixed_and_unsupported_genres() -> None:
    from typing import get_args
    from api.review import ReviewKind, guidance, ReviewContext
    titles=set()
    for kind in get_args(ReviewKind):
        guide=guidance(ReviewContext(kind=kind,genre="Trap, RnB / Modern Pop"))
        assert len(guide.criteria)==3
        for c in guide.criteria:
            assert c.experiment and c.listen_for and c.requires
            titles.add((c.family,c.title))
        assert not guidance(ReviewContext(kind=kind,genre="Techno")).criteria
    assert len(titles)==21
