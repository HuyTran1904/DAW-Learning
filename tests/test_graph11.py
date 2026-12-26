from coach import knowledge as kb
from coach.graph11 import walk, seeds
import pytest


@pytest.mark.parametrize("question,first,last", [
    ("Kick và 808 lấn nhau","trap-potila","fl-mixer"),
    ("Sidechain cần tách đường","fl-duck","fl-mixer"),
    ("Groove và swing","fl-swing-mix","fl-piano"),
])
def test_revoke_entire_path(tmp_path,question,first,last):
    kb.build(tmp_path)
    nodes=seeds(question)
    assert walk(nodes,tmp_path,"Ableton Live")==[]
    result=walk(nodes,tmp_path,"FL Studio")
    assert [row["id"] for path,row in result]==[first,last]
    assert len(result[-1][0])==2
    kb.remove(first,tmp_path)
    assert walk(nodes,tmp_path,"FL Studio")==[]
