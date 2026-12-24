#!/usr/bin/env python3
"""
One command for building a deck. Run from the repo root:

    python3 src/deck.py new               # start this week's parasha
    python3 src/deck.py new vayechi       # start a named deck
    python3 src/deck.py check vayechi     # merge pipeline/*.yaml into deck.json + validate
    python3 src/deck.py export vayechi    # check, then PNGs + the letter PDF

`new` fills in what is already known (series.yaml + Sefaria verses). The words and
picture prompts are then written by the agents in agents/definitions/.
"""

import argparse
import logging
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional

import yaml

import assemble_deck
import sefaria_client
import series

logger = logging.getLogger("deck")

REPO_ROOT = Path(__file__).resolve().parent.parent
DECKS_DIR = REPO_ROOT / "decks"

# The pipeline files in the order they are written (06 is the final review)
STEPS = ["00-series", "01-research", "02-structure", "02b-sensitivity",
         "03-content", "05-visual", "05b-image-qa", "06-editor"]


def deck_id_for(title: str) -> str:
    """'Lech Lecha' -> 'lech_lecha' (the ids used in series.yaml)."""
    return re.sub(r"[^a-z]+", "_", title.lower()).strip("_")


def find_entry(deck_id: str) -> Optional[dict]:
    """The deck's entry in series.yaml, or None."""
    return next((e for e in series.year_order(series.load_series()) if e["id"] == deck_id), None)


def recent_middot(deck_id: str) -> list:
    """Middot of the decks taught just before this one (they must not repeat)."""
    entries = series.year_order(series.load_series())
    before = entries[:[e["id"] for e in entries].index(deck_id)]
    return [e["middah"] for e in before if series.is_filled(e)][-series.NO_REPEAT_WINDOW:]


def next_step(deck_dir: Path) -> Optional[str]:
    """The first pipeline file that has not been written yet, or None when all exist."""
    return next((s for s in STEPS if not (deck_dir / "pipeline" / f"{s}.yaml").exists()), None)


def new(deck_id: Optional[str], decks_dir: Path = DECKS_DIR) -> int:
    ref = None
    if not deck_id:
        parasha = sefaria_client.fetch_current_parasha()
        if not parasha:
            logger.error("Could not reach Sefaria. Name the deck instead: deck.py new vayechi")
            return 1
        deck_id, ref = deck_id_for(parasha.title_en), parasha.ref
        logger.info(f"This week: {parasha.title_en} ({ref})")

    entry = find_entry(deck_id)
    if not entry:
        logger.error(f"'{deck_id}' is not in series.yaml")
        return 1

    series_file = decks_dir / deck_id / "pipeline" / "00-series.yaml"
    if series_file.exists():
        logger.info(f"Keeping existing {series_file}")
    else:
        middah = entry["middah"]
        start = {
            "agent": "00-series-planner",
            "deck_id": deck_id,
            "name_en": entry["name_en"],
            "name_he": entry["name_he"],
            "type": entry["type"],
            "holiday": entry["type"] == "holiday",
            "book": entry.get("book"),
            "ref": ref or "TBD",
            "middah": {"en": middah, "he": "TBD", "kid_phrase": "TBD", "gesture": "TBD"},
            "recent_middot": recent_middot(deck_id),
            "power_word": entry["power_word"],
            "review_words": [],
            "characters": entry.get("characters", []),
            "sensitivities": entry.get("sensitivities", []),
        }
        series_file.parent.mkdir(parents=True, exist_ok=True)
        series_file.write_text(yaml.safe_dump(start, allow_unicode=True, sort_keys=False), encoding="utf-8")
        logger.info(f"Wrote {series_file} (replace every TBD)")

    if sefaria_client.fetch_parasha_research(deck_id) is None:
        logger.warning(f"No verses fetched: add '{deck_id}' to RESEARCH_PLANS in src/sefaria_client.py")
    logger.info(f"Next: write {next_step(series_file.parent.parent) or 'nothing, all steps exist'}")
    return 0


def check(deck_id: str, decks_dir: Path = DECKS_DIR) -> int:
    _, report = assemble_deck.assemble(str(decks_dir / deck_id))
    logger.info(f"{deck_id}: {len(report.errors)} errors, {len(report.warnings)} warnings")
    logger.info(f"Next: {next_step(decks_dir / deck_id) or 'export'}")
    return 1 if report.errors else 0


def export(deck_id: str, paper: str) -> int:
    if check(deck_id):
        return 1
    # The exporter validates by itself too; check() already did it on this exact file.
    command = ["npm", "run", "export", deck_id, "--", "--backs", "--pdf", "--format", paper, "--skip-validate"]
    return subprocess.run(command, cwd=REPO_ROOT / "card-designer").returncode


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Start, check or export a deck")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("new", help="start a deck").add_argument("deck_id", nargs="?")
    commands.add_parser("check", help="build deck.json and validate it").add_argument("deck_id")
    exporter = commands.add_parser("export", help="check, then write PNGs and the PDF")
    exporter.add_argument("deck_id")
    exporter.add_argument("--format", choices=["letter", "5x7"], default="letter")
    args = parser.parse_args(argv)

    sefaria_client._setup_logging()
    if args.command == "new":
        return new(args.deck_id)
    if args.command == "check":
        return check(args.deck_id)
    return export(args.deck_id, args.format)


if __name__ == "__main__":
    sys.exit(main())
