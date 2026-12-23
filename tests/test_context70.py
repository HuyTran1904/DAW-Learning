from coach.music_request import slots
from api.clap68 import Take,respond


def test_melody_is_not_an_edit_even_with_a_project()->None:
    prior={"key":"A","mode":"minor","tempo":92,"style":"Trap","bars":4}
    for text in ("Từ Fa qua Mi tới Rê trên nền Rê thứ","Tu Do qua Re den Mi tren nen Do truong"):
        req=slots(text,"FL Studio",old=True,prior=prior)
        assert req.action=="other" and not req.missing and not req.explicit


def test_new_error_elsewhere_is_not_improvement_of_whole_performance()->None:
    base=Take(delta=[0.]*16)
    edited=Take(delta=[0.]*15+[40.])
    assert "1 vị trí khác" in respond(base,edited,0).feedback
