import sys
sys.path.insert(0, '.')
from main import analyze, sim

def test_water_issue():
    cat, dept, priority, hazard, keywords = analyze('Water leaking from the ceiling in classroom C204', 'high')
    assert cat == 'Plumbing'; assert dept == 'Facilities'; assert priority == 'high'; assert not hazard

def test_hazard():
    result=analyze('Electric sparking near the laboratory', 'medium')
    assert result[3] is True and result[2] == 'critical'

def test_duplicate_similarity():
    assert sim('water leaking ceiling classroom C204','ceiling leakage water classroom C204') > .4
