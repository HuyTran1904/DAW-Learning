from io import BytesIO

import numpy as np
import pytest
import soundfile as sf

pytest.importorskip("fastapi")
from api.review import Submission, review


def recording() -> bytes:
    # Six 1 second sections with independently known sample values.
    values=np.repeat([.125,.25,.125,.5,0.,.125],8000)
    audio=BytesIO()
    sf.write(audio,np.column_stack([values,-values]),8000,format="WAV",subtype="PCM_16")
    return audio.getvalue()


def test_whole_track_levels_follow_user_markers_without_mono_cancellation() -> None:
    labels=["Intro","Verse","Pre-Chorus","Chorus","Bridge","Outro"]
    q=Submission(kind="arrangement",markers=[{"name":s,"start":float(i)} for i,s in enumerate(labels)])
    result=review(q,recording())
    assert [s.name for s in result.sections]==labels
    assert [s.end for s in result.sections]==list(range(1,7))
    assert [s.db for s in result.sections]==[-18.06,-12.04,-18.06,-6.02,None,-18.06]
    assert result.sections[3].delta==12.04
    assert result.sections[4].delta is None and result.sections[5].delta is None
    assert len(result.curve)==12 and result.curve[8] is None
    assert result.curve[6]==-6.02
    assert result.metric is None and not result.clips
    assert result.findings[0].check and result.findings[0].limit
    assert "Chorus" in result.findings[0].evidence


@pytest.mark.parametrize("markers",[
    [("Intro",0)], [("Verse",0),("Bad",2)], [("Intro",0),("Outro",5.9)],
    [("Intro",0),("Verse",2),("Chorus",2)], [("Intro",0),("Outro",6)],
    [("Verse",1),("Chorus",2)], [("Intro",0),("Verse",2),("Outro",1)],
])
def test_invalid_markers_are_not_silently_reordered_or_clipped(markers:list[tuple[str,float]]) -> None:
    with pytest.raises(ValueError):
        review(Submission(kind="arrangement",markers=[{"name":s,"start":float(t)} for s,t in markers]),recording())


def test_repeated_markers_and_fractional_section_are_weighted_by_samples() -> None:
    result=review(Submission(kind="arrangement",markers=[{"name":"Verse","start":0.},
                    {"name":"Chorus","start":1.25},{"name":"Verse","start":3.}]),recording())
    assert result.sections[0].db==round(10*np.log10((.125**2+.25**2*.25)/1.25),2)
    assert result.sections[1].start==1.25 and result.sections[-1].end==6
    assert result.curve[2]==-12.04
    with pytest.raises(ValueError):
        review(Submission(kind="vocal",markers=[{"name":"Verse","start":0.},{"name":"Hook","start":1.}],aligned=True),recording(),recording())


def test_five_minute_map_is_bounded_and_last_bin_counts_only_present_samples() -> None:
    def make(seconds:float) -> bytes:
        audio=BytesIO()
        sf.write(audio,np.full(round(seconds*8000),.25),8000,format="WAV")
        return audio.getvalue()
    q=Submission(kind="arrangement",markers=[{"name":"Intro","start":0.},{"name":"Hook","start":8.}])
    long=review(q,make(300.))
    assert long.curve==[-12.04]*600
    assert review(q,make(9.1)).curve==[-12.04]*19
    with pytest.raises(ValueError):
        review(q,make(301.))


def test_stem_windows_are_cut_at_markers_even_when_straddling_silence() -> None:
    result=review(Submission(kind="arrangement",markers=[{"name":"Intro","start":0.},
                  {"name":"Verse","start":1.25},{"name":"Outro","start":4.25}]),recording())
    assert result.section_rate==8000
    intro,verse,outro=result.sections
    assert intro.levels==[-18.06,-18.06,-12.04]
    assert verse.levels==[-12.04,-12.04,-18.06,-18.06,-6.02,-6.02,None]
    assert outro.levels==[None,None,-18.06,-18.06]
    assert result.curve[8] is None


def test_subsection_levels_do_not_include_other_sections() -> None:
    f=BytesIO()
    wave=np.zeros(16000)
    wave[4000:6000]=.25
    wave[6000:8000]=.5
    sf.write(f,wave,8000,format="WAV")
    result=review(Submission(kind="arrangement",markers=[{"name":"Verse","start":0.},
                  {"name":"Hook","start":.75}]),f.getvalue())
    assert result.sections[0].levels==[None,-12.04]
    assert result.sections[1].levels==[-6.02,None,None]
    assert result.curve[1]==round(10*np.log10((.25**2+.5**2)/2),2)
