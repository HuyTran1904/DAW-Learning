"""Opened cases are regression only."""
import pytest
from test_review130 import flags, http, ask
from tools.eval14 import evaluate, INIT
from tools.lock14 import frozen


@pytest.mark.parametrize("i",[6,17,36,64,125,170,178,210,211,227,232,259,265,272,283,288,289,
                              7,19,74,171,205,241,244,256,260,281,13,33,54,84,107,2])
def test_recheck(http,flags,i):
    assert evaluate(http,i,frozen()[i])["ok"]


def test_open_editor_after_change(http,flags):
    before=ask(http,"Chốt 94 BPM",ask(http,INIT))
    a=ask(http,"Làm sao mở cửa sổ Piano roll?",before)
    assert not a["clips"] and "F7" in a["next_action"]
