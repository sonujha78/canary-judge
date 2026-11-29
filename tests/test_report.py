import json
from judge.report import render

R = json.load(open("results/error_regression.json"))


def test_replay_gives_same_report():
    assert render(R) == render(json.loads(json.dumps(R)))


def test_report_has_decision_and_gate():
    text = render(R)
    assert "ROLLBACK" in text and "Gate exit code: **2**" in text
