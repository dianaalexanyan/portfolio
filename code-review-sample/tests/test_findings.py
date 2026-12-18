"""Each test shows a finding from REVIEW.md in the old code, then the fix."""

import importlib.util
import sqlite3
from datetime import date
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).parents[1]


def load(folder):
    spec = importlib.util.spec_from_file_location(f"{folder}_sync", ROOT / folder / "sync_ads.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def row(campaign="Summer", spend=100.0, revenue=200.0, day="2026-09-01"):
    return {"date": day, "campaign": campaign, "spend": spend, "revenue": revenue}


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "ads.db")


@pytest.fixture
def before(db):
    module = load("before")
    module.DB = db
    return module


@pytest.fixture
def after():
    return load("after")


def count(db):
    with sqlite3.connect(db) as conn:
        return conn.execute("SELECT COUNT(*) FROM stats").fetchone()[0]


class FakeResponse:
    def __init__(self, status=200):
        self.status = status

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(str(self.status))

    def json(self):
        return {"data": []}


@pytest.fixture
def sent(monkeypatch):
    """Record the request instead of sending it."""
    calls = []

    def fake_get(url, **kwargs):
        calls.append({"url": url, **kwargs})
        return FakeResponse()

    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setenv("ADS_API_KEY", "from-environment")
    return calls


def test_1_key_is_kept_out_of_the_url(before, after, sent):
    before.get_stats("2026-09-01")
    assert before.API_KEY in sent[0]["url"]

    after.get_stats(date(2026, 9, 1))
    assert "from-environment" not in str(sent[1]["url"]) + str(sent[1]["params"])
    assert sent[1]["headers"]["Authorization"] == "Bearer from-environment"


def test_2_sql_injection(before, after, db):
    attack = "nothing' OR '1'='1"
    before.save([row(spend=100, revenue=300)])
    assert before.report(attack) == 3  # reads another campaign's data
    assert after.roas(db, attack) is None


def test_3_rows_are_not_lost_silently(before, after, db):
    before.save([row(campaign="Women's shoes")])
    assert count(db) == 0  # the apostrophe broke the SQL and the error was hidden

    Path(db).unlink()
    after.save(db, [row(campaign="Women's shoes")])
    assert count(db) == 1
    with pytest.raises(sqlite3.Error):
        after.save(db, [row(campaign="Good"), row(campaign="Bad", spend=None)])
    assert count(db) == 1  # all or nothing: "Good" was not half-saved


def test_4_running_twice_does_not_duplicate(before, after, db):
    before.save([row()])
    before.save([row()])
    assert count(db) == 2

    Path(db).unlink()
    after.save(db, [row(revenue=200)])
    after.save(db, [row(revenue=250)])
    assert count(db) == 1
    assert after.roas(db, "Summer") == 2.5  # and the corrected figure wins


def test_5_roas_is_weighted_by_spend(before, after, db):
    rows = [row(spend=10, revenue=100), row(spend=1000, revenue=500, day="2026-09-02")]
    before.save(rows)
    assert before.report("Summer") == 5.25  # looks very profitable

    Path(db).unlink()
    after.save(db, rows)
    assert after.roas(db, "Summer") == pytest.approx(0.594, abs=0.001)  # it loses money


def test_6_day_without_spend_does_not_crash(before, after, db):
    before.save([row(spend=0, revenue=0)])
    with pytest.raises(ZeroDivisionError):
        before.report("Summer")

    Path(db).unlink()
    after.save(db, [row(spend=0, revenue=0)])
    assert after.roas(db, "Summer") is None


def test_7_request_has_a_timeout_and_checks_status(before, after, sent, monkeypatch):
    before.get_stats("2026-09-01")
    after.get_stats(date(2026, 9, 1))
    assert "timeout" not in sent[0] and sent[1]["timeout"] == 30

    monkeypatch.setattr(requests, "get", lambda *a, **k: FakeResponse(500))
    assert before.get_stats("2026-09-01") == []  # a failed call looks like "no data"
    with pytest.raises(requests.HTTPError):
        after.get_stats(date(2026, 9, 1))
