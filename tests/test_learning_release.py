import pytest
from coach import assessments, history
from coach.course import deadlines, import_course, mappings
from coach.priorities import prioritize
from coach.settings_ui import erase_library


def test_syllabus_deadlines_and_atomic_validation(tmp_path):
    path = tmp_path/"practice.sqlite3"
    header = "lesson,skill,resource,due\n"
    import_course(path, header+"Piano,piano_triads,chapter 1,2027-01-05")
    result = prioritize({}, [], deadlines(mappings(path)))
    assert result[0].skill == "pulse" and "2027-01-05" in result[0].reason
    with pytest.raises(ValueError):
        import_course(path, header+"Valid,pulse,,\nInvalid,unknown,,")
    assert len(mappings(path)) == 1
    erase_library(path)
    assert mappings(path) == []


def test_mastery_requires_human_and_two_current_reviews(tmp_path):
    path = tmp_path/"practice.sqlite3"
    with history.database(path) as conn:
        conn.executemany("INSERT INTO versions(project,version,metrics) VALUES('test',?, '{}')", [("one",),("two",)])
    highest = assessments.RATINGS[-1]
    assessments.save(path,"pulse",1,highest,highest,"new take")
    with pytest.raises(ValueError):
        assessments.confirm_mastery(path,"pulse",1,1,"same take")
    with pytest.raises(ValueError):
        assessments.confirm_mastery(path,"pulse",1,2,"missing review")
    assessments.save(path,"pulse",2,highest,highest,"transferred to another tempo")
    assert assessments.mastery(path,"pulse") is None
    assessments.confirm_mastery(path,"pulse",1,2,"Repeated independently")
    assert assessments.mastery(path,"pulse") == "Repeated independently"
    assessments.save(path,"pulse",1,assessments.RATINGS[0],highest,"changed judgment")
    assert assessments.mastery(path,"pulse") is None


def test_syllabus_rejects_duplicate_headers_and_identifies_invalid_date_row(tmp_path):
    path = tmp_path / "practice.sqlite3"
    with pytest.raises(ValueError, match="tiêu đề"):
        import_course(path, "lesson,skill,resource,due,due\nTempo,pulse,,2027-01-01,")
    with pytest.raises(ValueError, match="Dòng 3"):
        import_course(path, "lesson,skill,resource,due\nTempo,pulse,,\nGroove,pulse,,2027-02-30")
    assert mappings(path) == []
