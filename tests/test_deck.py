"""Tests for src/deck.py, the single deck command."""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import deck  # noqa: E402
import sefaria_client  # noqa: E402


def test_deck_ids_match_series_yaml():
    assert deck.deck_id_for("Vayechi") == "vayechi"
    assert deck.deck_id_for("Lech Lecha") == "lech_lecha"
    assert deck.find_entry("lech_lecha")
    assert deck.find_entry("nope") is None


def test_new_uses_this_weeks_parasha_and_never_overwrites(tmp_path, monkeypatch):
    week = sefaria_client.Parasha("Vayechi", "ויחי", "Genesis 47:28-50:26", "", [], "Genesis")
    monkeypatch.setattr(sefaria_client, "fetch_current_parasha", lambda: week)
    monkeypatch.setattr(sefaria_client, "fetch_parasha_research", lambda deck_id: {"verses": []})
    assert deck.new(None, tmp_path) == 0
    path = tmp_path / "vayechi" / "pipeline" / "00-series.yaml"
    written = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert written["deck_id"] == "vayechi" and written["ref"] == "Genesis 47:28-50:26"
    assert deck.next_step(tmp_path / "vayechi") == "01-research"

    path.write_text("mine", encoding="utf-8")
    assert deck.new("vayechi", tmp_path) == 0
    assert path.read_text(encoding="utf-8") == "mine"


def test_new_stops_when_sefaria_is_down_or_deck_unknown(tmp_path, monkeypatch):
    monkeypatch.setattr(sefaria_client, "fetch_current_parasha", lambda: None)
    assert deck.new(None, tmp_path) == 1
    assert deck.new("nope", tmp_path) == 1
    assert not list(tmp_path.iterdir())


def test_export_stops_when_check_fails(monkeypatch):
    monkeypatch.setattr(deck, "check", lambda deck_id: 1)
    monkeypatch.setattr(deck.subprocess, "run", lambda *a, **k: pytest_fail())
    assert deck.export("vayechi", "letter") == 1


def pytest_fail():
    raise AssertionError("export must not run after a failed check")
