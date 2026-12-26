from pathlib import Path
import pytest
from api.coaching import Question,coach
from api.turn36 import Conversation
from tools.dev65 import chains


@pytest.mark.parametrize("i",range(120))
def test_open_dialogue(i:int) -> None:
    state=None
    from api.turn36 import continue_turn
    # Use actual API in tools.bench65. Exercise the state machine here.
    for raw,expected,action in list(chains())[i][1]:
        turn=continue_turn(raw,"",state,"","FL Studio")
        assert bool(turn.clarify)==(action=="ask"),raw
        if turn.clarify:
            assert state.composition.model_dump()==expected
            continue
        assert turn.plan and turn.plan.model_dump()==expected,raw
        assert turn.listen==(action=="play")
        if action=="undo":
            assert turn.intent=="undo"
        state=turn.advance(state)


def test_revision_undo_and_idempotence(tmp_path: Path) -> None:
    def ask(text:str,state: Conversation|None=None):
        return coach(Question(question=text,daw="FL Studio",conversation=state),root=tmp_path)
    a=ask("Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM")
    b=ask("Giữ tempo, đổi sang Trap rồi cho nghe",a.conversation)
    assert b.conversation.revision!=a.conversation.revision
    assert len(b.clips)==2 and all(c.revision==b.conversation.revision for c in b.clips)
    assert ask("Hoàn tác",b.conversation).conversation.composition==a.conversation.composition
    assert ask("Đừng phát thử",b.conversation).conversation==b.conversation
    assert ask("Đổi sang 3/4",b.conversation).conversation==b.conversation
    assert not ask("Hoàn tác").clips
