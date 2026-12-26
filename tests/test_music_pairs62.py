"""Curated contrast pairs. Controls for deduplication, never training examples."""
import pytest
from tools.groups59 import plan


@pytest.mark.parametrize("a,b,match",[
    ("How do I lower the kick volume in FL Studio?","Làm sao giảm âm lượng kick trong FL Studio?",True),
    ("How can I mute the snare in the Channel Rack?","Cách tắt tiếng snare trong Channel Rack?",True),
    ("Em muốn tăng âm lượng vocal trong Mixer","Làm thế nào để tăng mức âm của giọng hát trong Mixer?",True),
    ("Cách xuất một đoạn loop thành WAV","How do I export a loop as WAV?",True),
    ("Làm sao giảm âm lượng kick trong FL Studio?","Cách tăng âm lượng kick trong FL Studio?",False),
    ("Làm sao giảm âm lượng kick trong FL Studio?","Giảm âm lượng snare trong FL Studio",False),
    ("Ghi MIDI trong Piano roll","Ghi âm vocal trong Playlist",False),
    ("Cách mute kick trong Channel Rack","Cách solo kick trong Channel Rack",False),
    ("Cách xuất một đoạn loop thành WAV","How do I export a loop as MIDI?",False),
    ("Đổi từ C major sang A minor","Đổi từ A minor sang C major",False),
    ("Nghe C major trước khi thu","Nghe C minor trước khi thu",False),
    ("Giảm âm lượng kick trong Mixer","Không giảm âm lượng kick trong Mixer",False),
])
def test_music_translation_and_polarity(a: str,b: str,match: bool) -> None:
    inputs=[dict(lesson=str(i),author=str(i),project=str(i),family=str(i),provenance=str(i),
                 references=[],request=t,proposed_answer=f"separate response {i}") for i,t in enumerate([a,b])]
    summary,_=plan(inputs)
    assert (summary["groups"]==1)==match
