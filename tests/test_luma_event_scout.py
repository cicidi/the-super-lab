"""The code blocks of luma-event-scout, run as they stand against a pretended Luma API."""
import io
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "personal-skills/luma-event-scout/SKILL.md"
BOND = "cal-JTdFQadEz0AOxyV"
SF, NEW_YORK, STANFORD = (37.79, -122.40), (40.71, -74.00), (37.43, -122.17)


def cal(letter):
    return "cal-" + letter * 15


def entry(slug, calendar, at=SF, kind="offline", days=3, **more):
    event = {"name": slug, "url": slug, "calendar_api_id": calendar, "location_type": kind,
             "start_at": (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
             "coordinate": {"latitude": at[0], "longitude": at[1]} if at else None}
    return {"event": event, "guest_count": 0, "ticket_info": {"is_free": True}, "hosts": [], **more}


def scout(monkeypatch, home, calendars, pages=None):
    """`calendars`: id -> entries, or an exception. `pages`: event slug -> the text of its page."""
    def urlopen(request, timeout=None):
        url = request.full_url
        if "get-items" not in url:
            return io.BytesIO((pages or {}).get(url.rsplit("/", 1)[1], "").encode())
        found = calendars.get(re.search(r"calendar_api_id=([^&]+)", url)[1], [])
        if isinstance(found, Exception):
            raise found
        return io.BytesIO(json.dumps({"entries": found}).encode())

    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    blocks = re.findall(r"```python\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S)
    names = {}
    exec("\n".join(b for b in blocks if "playwright" not in b), names)
    return names


def kept(names):
    return {e["name"] for e in names["bay_events"]}


def test_only_events_of_the_bay_area_and_the_window_are_kept(monkeypatch, tmp_path):
    names = scout(monkeypatch, tmp_path, {BOND: [
        entry("sf", BOND), entry("stanford", BOND, at=STANFORD), entry("new-york", BOND, at=NEW_YORK),
        entry("on-zoom", BOND, at=None, kind="zoom"), entry("place-not-published", BOND, at=None),
        entry("next-year", BOND, days=60)]})
    assert kept(names) == {"sf", "stanford", "place-not-published"}


def test_calendars_are_followed_until_no_new_one_appears(monkeypatch, tmp_path):
    names = scout(monkeypatch, tmp_path, {
        BOND: [entry("one", cal("a"))], cal("a"): [entry("two", cal("b"))], cal("b"): [entry("three", cal("b"))],
        cal("c"): [entry("four", cal("d"))], cal("d"): [entry("five", cal("d"))],
    }, pages={"three": f"<a href='{cal('c')}'>"})
    assert kept(names) == {"one", "two", "three", "four", "five"}


def test_new_calendars_are_kept_on_this_machine_and_used_by_the_next_run(monkeypatch, tmp_path):
    scout(monkeypatch, tmp_path, {BOND: [entry("one", cal("a")), entry("far", cal("f"), at=NEW_YORK)]})
    file = tmp_path / "project/luma/calendars.json"
    assert json.loads(file.read_text()) == [cal("a")]
    names = scout(monkeypatch, tmp_path, {cal("a"): [entry("later", cal("a"))]})
    assert kept(names) == {"later"} and json.loads(file.read_text()) == [cal("a")]


def test_a_broken_calendar_does_not_end_the_run(monkeypatch, tmp_path):
    names = scout(monkeypatch, tmp_path, {BOND: [entry("one", cal("a"))], cal("a"): OSError("503")})
    assert kept(names) == {"one"} and names["failed"] == {cal("a"): "503"}


def test_a_renamed_field_stops_the_run_instead_of_letting_every_event_through(monkeypatch, tmp_path):
    with pytest.raises(SystemExit, match="API changed"):
        scout(monkeypatch, tmp_path, {BOND: [entry("one", BOND, at=None)]})
    assert not (tmp_path / "project").exists()
