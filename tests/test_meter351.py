"""Beat labels must never depend on a later signature."""
from io import BytesIO

import mido
import pytest

from api.review import Submission, review
from coach.studio_review import grid


def meter_file(*changes: tuple[int, int, int], separate: bool = False, performance: bool = False) -> bytes:
    song = mido.MidiFile(type=int(separate), ticks_per_beat=480)
    notes = song.add_track()
    meta = song.add_track() if separate else notes
    events = [(t, meta, mido.MetaMessage("time_signature", numerator=n, denominator=d)) for t,n,d in changes]
    if performance:
        events.extend([(960, meta, mido.MetaMessage("set_tempo", tempo=1000000)),
                       (0, notes, mido.Message("control_change", control=64, value=127)),
                       (900, notes, mido.Message("control_change", control=64, value=0))])
    for t in range(0,3840,480):
        events.append((t, notes, mido.Message("note_on", note=36, velocity=100)))
        events.append((t+48, notes, mido.Message("note_off", note=36)))
    last: dict[int,int] = {}
    for tick,track,event in sorted(events,key=lambda e:e[0]):
        track.append(event.copy(time=tick-last.get(id(track),0)))
        last[id(track)]=tick
    out=BytesIO()
    song.save(file=out)
    return out.getvalue()


@pytest.mark.parametrize("changes", [
    [(1920,3,4)], [(0,4,4),(1920,3,4)], [(1440,6,8)], [(0,3,4),(0,4,4)],
    [(1919,3,4)], [(1921,3,4)], [(0,3,4),(1920,4,4),(2880,3,4)],
])
@pytest.mark.parametrize("separate", [False,True])
def test_changed_meter_never_grades(changes: list[tuple[int,int,int]], separate: bool) -> None:
    raw=meter_file(*changes,separate=separate)
    with pytest.raises(ValueError, match="Chia tệp"):
        grid(raw,36,1,0,0)
    with pytest.raises(ValueError, match="Chia tệp"):
        review(Submission(kind="groove",division=1),raw)


def test_meter_map_with_tempo_pedal_and_pickup() -> None:
    implicit=grid(meter_file(),36,1,0,0)
    assert implicit==grid(meter_file((0,4,4),(1440,4,4)),36,1,0,0)
    assert implicit==grid(meter_file((1920,4,4)),36,1,0,0)
    assert (implicit[3].bar,implicit[3].beat,implicit[3].time)==(1,4,1.5)
    rows=grid(meter_file((0,3,4),(1920,3,4),performance=True),36,2,.6,0,.5)
    assert [(r.bar,r.beat,r.time) for r in rows[:5]]==[(0,3,0),(1,1,.5),(1,2,1),(1,3,2),(2,1,3)]
    assert all(abs(r.delta)<1e-6 for r in rows)
