"""Open development conversations. The accepted test split is never loaded here."""
from base64 import b64decode
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

from api.coaching import coach, Question
from coach import knowledge

STARTS=["Làm R&B 4 ô Rê thứ","lam RnB 4 o Re thu","Viết vòng hợp âm R&B 4 bars D minor",
        "Em muốn làm R&B 4 ô Rê thứ","Vòng hợp âm Neo Soul 4 ô Rê thứ"]
EASY=["cho dễ đánh hơn","don gian hon","đánh bằng một tay","cho em bản dễ hơn","dễ chơi hơn"]
RECORD=["Em lỡ quên thu","Em quên bấm Record khi chơi trong FL","Quên ghi lại trong FL Studio",
        "Em quên bấm thu trong FL","Em lỡ quên bấm Record"]
EDIT=["Lỡ Ctrl A bỏ sao","Em lỡ bấm Ctrl+A","tắt Ctrl A như nào","hủy chọn hết sau Ctrl A","lo bam ctrl a"]
TRIM=["Cắt bớt phần thừa đã thu","Ghi dài quá cắt sao","Thu dài cần cắt bớt","cat doan thua khi thu","Cắt ngắn phần thu thừa"]


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    path=tmp_path_factory.mktemp("talk")
    knowledge.build(path)
    return path


class Chat:
    def __init__(self, root: Path):
        self.root=root
        self.state: dict={}

    def __call__(self,text: str):
        answer=coach(Question(question=text,daw="FL Studio",**self.state),root=self.root)
        self.state=dict(previous=answer.topic,symbol=answer.symbol)
        if getattr(answer,"conversation",None):
            self.state["conversation"]=answer.conversation
        assert answer.next_action and not answer.observations
        return answer


@pytest.mark.parametrize("i",range(5))
def test_composition_and_return(i: int, root: Path) -> None:
    talk=Chat(root)
    assert "Dm" in talk(STARTS[i]).next_action
    assert "hai nốt" in talk(EASY[i]).next_action
    assert "8 ô" in talk("đổi sang 8 ô").summary
    listen=talk("thử nghe")
    assert len(listen.clips)==2
    assert listen.clips[0].harmony==["Dm","B♭","F","C"]*2
    assert "kick" in talk("giờ làm trống").next_action.lower()
    assert "8 ô" in talk("quay lại hợp âm").summary
    assert "Dm" in talk("Tại sao lại như vậy?").next_action


@pytest.mark.parametrize("i",range(5))
def test_capture_and_export(i: int, root: Path) -> None:
    talk=Chat(root)
    assert talk(RECORD[i]).scope=="missing"
    assert "Dump score" in talk("em dùng phím MIDI").next_action
    lost=talk("còn nếu là micro?")
    assert lost.scope=="missing" and "Dump score" not in lost.next_action
    assert "Split mixer tracks" in talk("vậy xuất riêng từng kênh").next_action
    single=talk("không, chỉ xuất một bản nghe")
    assert single.sources[0].id.startswith("fl-render:") and "bật Split" not in single.next_action


@pytest.mark.parametrize("i",range(5))
def test_pending_editor(i: int,root: Path) -> None:
    talk=Chat(root)
    assert talk(EDIT[i]).choices
    assert "Ctrl+D" in talk("Piano roll").next_action
    assert "Playlist" in talk("còn ở Playlist?").summary
    assert "D9" in talk("Hợp âm D9 gồm những nốt gì?").summary
    assert "Ctrl+D" not in talk("Piano roll").next_action


@pytest.mark.parametrize("i",range(5))
def test_pending_trim(i: int,root: Path) -> None:
    talk=Chat(root)
    assert talk(TRIM[i]).choices
    assert "cạnh phải" in talk("nốt MIDI").next_action
    assert "Slice" in talk("còn clip Playlist?").next_action
    assert "Bỏ chọn" in talk("Bỏ chọn trong Piano roll").summary


@pytest.mark.parametrize("i",range(5))
def test_correction_without_leaking_session(i: int, root: Path) -> None:
    talk=Chat(root)
    assert "Dm" in talk(STARTS[i]).next_action
    assert "Cm" in talk("Không, chuyển sang Đô thứ").next_action
    assert "8 ô" in talk("doi thanh 8 o").summary
    reply=talk("thử nghe")
    assert reply.clips[1].harmony[0]=="Cm"
    assert not Chat(root)("thử nghe").clips


@pytest.mark.parametrize("i",range(5))
def test_withdrawn_does_not_restore(i: int, tmp_path: Path) -> None:
    talk=Chat(tmp_path)
    first=talk(STARTS[i])
    assert "Dm" in first.next_action
    assert "Dm" in talk("đổi sang 8 ô").next_action
    assert "kick" in talk("giờ làm trống").next_action.lower()
    knowledge.remove(first.sources[0].id.split(":")[0],tmp_path)
    reply=talk("quay lại hợp âm")
    assert not reply.clips and not reply.sources and reply.scope=="missing"
    assert not talk("thử nghe").clips


def test_preview_chord_and_timing(root: Path) -> None:
    talk=Chat(root)
    talk(STARTS[0])
    talk("đổi sang 8 ô")
    reply=talk("thử nghe")
    assert len(reply.clips)==2 and reply.demo_seconds==16
    for clip in reply.clips:
        rate,wave=wavfile.read(BytesIO(b64decode(clip.wav)))
        assert len(wave)==round(rate*reply.demo_seconds)
        assert wave.max()<1
        for i,midi in enumerate([50,58,53,48]*2):
            bar=np.split(wave,8)[i]
            power=np.abs(np.fft.rfft(bar))
            index=round(440*2**((midi-69)/12)*len(bar)/rate)
            assert power[index-1:index+2].max()>0.12*power.max()

@pytest.mark.parametrize("root_note,expected", [
    ("C",["Cm","A♭","E♭","B♭"]), ("F#",["F♯m","D","A","E"]), ("Eb",["E♭m","C♭","G♭","D♭"]),
])
def test_score_exports_the_played_voicing(root_note: str,expected: list[str]) -> None:
    import mido
    from coach.practice_score import progression_pair
    for index,score in enumerate(progression_pair(root_note,4,True,96)):
        assert list(score.labels)==expected
        song=mido.MidiFile(file=BytesIO(score.midi()))
        assert song.length==pytest.approx(10)
        clock=0
        played=[]
        for m in song.tracks[0]:
            clock+=m.time
            if m.type=="note_on":
                played.append((clock,m.note))
        assert len(played)==8 and [tick for tick,_ in played]==[n*1920 for n in range(4) for _ in range(2)]
        assert played==[(note.tick,note.pitch) for note in score.notes]
        assert all(n.length==(1800,960)[index] for n in score.notes)


def test_speech_is_not_a_key_change(root: Path) -> None:
    chat=Chat(root)
    a=chat("Viết vòng hợp âm R&B 4 ô, em thử nghe")
    assert "Em" not in a.next_action
    assert chat("đổi sang 8 ô").conversation.composition.bars==8
    b=chat("đổi sang 90 bpm")
    assert b.conversation.composition.tempo==90
    assert not chat("Không, em không muốn đổi sang Đô thứ").clips
    assert not chat("thử nghe").clips
