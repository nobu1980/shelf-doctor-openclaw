import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from shelf_doctor import diagnose, escalation, parse_number


def row(**kw):
    base = {"name": "x", "views": "100", "opens": "50", "purchases": "1",
            "revenue": "500", "waiting_hours": "1"}
    base.update(kw)
    return base


def test_unknown_is_not_zero():
    assert parse_number("unknown") is None
    assert parse_number("") is None
    assert diagnose(row(opens="unknown"))["stage"] == "DATA_GAP"


def test_not_seen():
    assert diagnose(row(views="0", opens="0", purchases="0"))["stage"] == "NOT_SEEN"


def test_not_opened_under_5_percent():
    r = diagnose(row(views="58", opens="2", purchases="0"))
    assert r["stage"] == "NOT_OPENED"
    assert r["open_rate"] == round(2 / 58, 4)


def test_not_bought():
    assert diagnose(row(purchases="0"))["stage"] == "NOT_BOUGHT"


def test_selling():
    assert diagnose(row())["stage"] == "SELLING"


def test_escalation_ladder():
    assert escalation(1) == "watch"
    assert escalation(24).startswith("24h")
    assert escalation(48).startswith("48h")
    assert escalation(72).startswith("72h")
    assert escalation(None) == "unknown"


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("all tests passed")
