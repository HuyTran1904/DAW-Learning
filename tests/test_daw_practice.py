from io import BytesIO
import mido
import pytest
from api.midi import PracticeScore, read_region, write_region


def test_excerpt_smf_preserves_crossings_and_silence():
    rows = [dict(layer=layer,track="Bass" if layer=="Bass" else "Piano",
                 tick=tick,pitch=pitch,length=length,velocity=77)
            for layer,tick,pitch,length in [
                ("Bass",11510,40,90),("Keys",11880,64,370),("Keys",11880,72,470),
                ("Keys",11880,67,370),("Keys",11901,71,111),("Bass",19100,43,300)]]
    score = PracticeScore(notes=rows,bpm=96,start=6,bars=4)
    before = score.model_dump()
    mid=mido.MidiFile(file=BytesIO(write_region(score)))
    assert (mid.type,mid.ticks_per_beat,len(mid.tracks))==(1,480,3)
    assert mid.tracks[0][1].tempo==625000
    assert mid.length==10
    seen=[]
    for t in mid.tracks:
        clock=0
        for m in t:
            clock+=m.time
            if m.type=="note_on":
                seen.append((m.channel,m.note,clock,m.velocity))
        assert clock==7680
    assert sorted(seen)==[(0,64,360,77),(0,67,360,77),(0,71,381,77),(0,72,360,77),
                          (1,40,0,77),(1,43,7580,77)]
    assert [n.length for n in read_region(write_region(score)).notes if n.channel==2]==[80,100]
    assert before==score.model_dump()


def test_known_binary_file_with_leading_and_trailing_rest():
    raw=bytes.fromhex("4d546864000000060000000101e0 4d54726b0000000f 8268902864 8370902800 8820ff2f00")
    clip=read_region(raw)
    assert clip.notes[0].tick==360
    assert clip.notes[0].length==496
    assert clip.end==1912


@pytest.mark.parametrize("data",[b"",b"flp",b"MThd"+bytes(32)])
def test_corrupt_input(data:bytes):
    with pytest.raises(ValueError):
        read_region(data)



def test_daw_reminder_distinct_material_and_exact_boundaries():
    from datetime import datetime, timezone
    from json import dumps
    from api.production import PageRow, trial_reviews

    rows = []
    def add(seconds:int, source:str, help_used:bool=False):
        rows.append(PageRow(revision=len(rows)+1, saved=datetime.fromtimestamp(1700000000+seconds,timezone.utc).isoformat(),
            payload=dumps(dict(kind="web",id=source,plan=dict(source=source,lesson=3,help=help_used),
                               reason="shorter bass",decision="Giữ gốc"))))
        return trial_reviews(rows)[2]

    assert not add(0,"a").due
    assert not add(0,"b",True).due
    assert add(0,"b").due==1700000000+172800
    assert add(0,"b").distinct==2
    assert add(172799,"c").round==1
    assert add(172800,"d").due==1700000000+172800+604800
    assert add(172801,"d").round==2
    assert add(777599,"e").round==2
    assert add(777600,"f").round==3
    assert add(777601,"f").due==0
    assert add(777602,"g",True).round==3



@pytest.mark.parametrize("hex_data", [
    "4d546864000000060000000101e04d54726b0000000400ff2f00",
    "4d546864000000060002000101e04d54726b0000000f826890286483709028008820ff2f00",
    "4d546864000000060000000101e04d54726b000000080090286400ff2f00",
])
def test_reject_empty_smf_async_and_missing_end(hex_data:str):
    with pytest.raises(ValueError):
        read_region(bytes.fromhex(hex_data))



def test_wav_upload_cancelled_when_leaving_early(tmp_path):
    import asyncio
    from api.main import create_app

    path = tmp_path / "isolated.sqlite3"
    app = create_app(path)
    sent = []
    chunks = [{"type":"http.request","body":b"RIFF","more_body":True}]

    async def receive():
        return chunks.pop() if chunks else {"type":"http.disconnect"}

    async def send(message):
        sent.append(message)

    asyncio.run(app(dict(type="http",method="POST",path="/api/v1/self/wave",
        scheme="http",query_string=b"slot=A",asgi={"version":"3.0","spec_version":"2.4"},
        headers=[(b"host",b"127.0.0.1"),(b"x-classroom",b"1"),(b"content-length",b"128")]),
        receive,send))
    assert sent[0]["status"]==499
    assert not path.exists()

