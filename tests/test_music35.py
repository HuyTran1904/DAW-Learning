"""Independent tick fixtures at 480 PPQ and 120 BPM. One tick = 1/960 s."""
from io import BytesIO
from itertools import permutations

import mido
import pytest

from coach.genre_checks import genre_groups, listening_checks
from coach.studio_review import grid, voicings

Event = tuple[int, str, int, int]


def smf(*tracks: list[Event]) -> bytes:
    song = mido.MidiFile(type=1, ticks_per_beat=480)
    for events in tracks:
        lane = song.add_track()
        previous = 0
        for tick, action, value, channel in events:
            delta = tick - previous
            previous = tick
            if action == "pedal":
                msg = mido.Message("control_change", control=64, value=value, channel=channel, time=delta)
            else:
                msg = mido.Message("note_off" if action == "off" else "note_on",
                                   note=value, velocity=0 if action == "zero" else 80,
                                   channel=channel, time=delta)
            lane.append(msg)
    buf = BytesIO()
    song.save(file=buf)
    return buf.getvalue()


@pytest.mark.parametrize("release", ["off", "zero"])
@pytest.mark.parametrize("channel", [0, 1])
def test_tied_boundary(release: str, channel: int) -> None:
    for tied in permutations([(480, "on", 64, channel), (480, release, 60, 0)]):
        raw = smf([(0, "on", 60, 0), *tied])
        assert voicings(raw) == [(0., (60,)), (.5, (64,))]


@pytest.mark.parametrize("tick,expected", [(479, (64,)), (480, (64,)), (481, (60, 64))])
def test_track_order_and_one_tick_overlap(tick: int, expected: tuple[int, ...]) -> None:
    first = [(0, "on", 60, 0), (tick, "off", 60, 0)]
    second = [(480, "on", 64, 0)]
    for raw in (smf(first, second), smf(second, first)):
        assert voicings(raw)[-1] == (.5, expected)


@pytest.mark.parametrize("pedal,expected", [(0, (64,)), (63, (64,)), (64, (60, 64)), (127, (60, 64))])
def test_pedal_at_release_is_scoped(pedal: int, expected: tuple[int, ...]) -> None:
    for tied in permutations([(480, "on", 64, 0), (480, "off", 60, 0), (480, "pedal", pedal, 0)]):
        raw = smf([(0, "on", 60, 0), (0, "on", 61, 1), *tied, (480, "off", 61, 1)],
                  [(0, "on", 62, 0), (480, "off", 62, 0)])
        assert voicings(raw)[-1] == (.5, expected)


def test_same_tick_pedal_up_expires_tails() -> None:
    for tied in permutations([(480, "on", 64, 0), (480, "pedal", 0, 0)]):
        raw = smf([(0, "pedal", 127, 0), (0, "on", 60, 0), (240, "off", 60, 0), *tied])
        assert voicings(raw) == [(0., (60,)), (.5, (64,))]


def test_same_pitch_retrigger_and_grid() -> None:
    for tied in permutations([(480, "on", 60, 0), (480, "off", 60, 0)]):
        raw = smf([(0, "on", 60, 0), *tied, (720, "on", 67, 0), (960, "off", 60, 0)])
        assert voicings(raw) == [(0., (60,)), (.5, (60,)), (.75, (60, 67))]
        assert [(h.time, h.duration) for h in grid(raw, 60, 1, 0, 0)] == [(0., .5), (.5, .5)]


@pytest.mark.parametrize("alias", ["R&B", "R & B", "RNB", "RnB", "rhythm and blues",
                                    "Rhythm & Blues", "Contemporary RnB", "Alternative R&B", "neo-soul"])
def test_rnb_aliases(alias: str) -> None:
    assert genre_groups([alias]) == ["R&B"]
    assert listening_checks("pocket", [alias]) == listening_checks("pocket", ["R&B"])


@pytest.mark.parametrize("genre", ["Modern Pop", "Synth-pop", "Bedroom Pop", "Indie Pop",
                                    "Dance Pop", "V-Pop", "C-Pop", "Mandopop", "K-Pop",
                                    "J-Pop", "Alternative Pop"])
def test_pop_family(genre: str) -> None:
    assert genre_groups([genre]) == ["Pop"]
    assert listening_checks("arrangement", [genre]) == listening_checks("arrangement", ["Pop"])


def test_genre_boundaries_and_combinations() -> None:
    assert genre_groups(["bootstrap, popular, soulful, soulmates, trapped, popcorn"]) == []
    assert genre_groups(["Trap Soul"]) == ["R&B", "Trap"]
    assert genre_groups(["Pop RnB"]) == ["Pop", "R&B"]
    assert genre_groups(["RnB / Melodic Trap + Pop Ballad", "Neo Soul"]) == ["Ballad", "Pop", "R&B", "Trap"]


@pytest.mark.parametrize("notes,labels",[
    ((52,55,60),["C/E"]), ((60,64,67,70,74),["C9"]), ((60,64,67,71,74),["Cmaj9"]),
    ((60,64,67,69),["C6","Am7/C"]), ((60,67),[]), ((60,64,67,72),["C"]),
    ((50,53,57,60,64),["Dm9"]), ((55,59,62,65),["G7"]),
])
def test_pitch_sets(notes: tuple[int,...], labels: list[str]) -> None:
    from coach.studio_review import chord_choices
    assert chord_choices(notes)==labels


@pytest.mark.parametrize("drift",[-10,0,10])
def test_grid_drift(drift: int) -> None:
    from coach.studio_review import timing_trend
    events=[]
    for i in range(8):
        tick=i*(480+drift)+90
        events.extend([(tick,"on",36,0),(tick+10,"off",36,0)])
    hits=grid(smf(events),36,1,0.,0.)
    expected=f"{drift*1000/480:+.2f} ms/s"
    assert expected in timing_trend(hits)
    assert not timing_trend(hits[:3])
