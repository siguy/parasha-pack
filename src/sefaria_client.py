"""
Sefaria API client: current parasha info, plus a research cache of key verses.

Research cache:
    cd src && python3 sefaria_client.py research bereshit
    -> writes research/bereshit.yaml (skipped if it already exists; add --refresh to refetch)
"""

import json
import logging
import sys
import urllib.parse
import urllib.request
import urllib.error
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

import yaml

logger = logging.getLogger("sefaria_client")


@dataclass
class Parasha:
    """Represents a weekly Torah portion."""
    title_en: str
    title_he: str
    ref: str
    description: str
    aliyot: list[str]
    book: str


def fetch_current_parasha(diaspora: bool = True) -> Optional[Parasha]:
    """
    Fetch the current week's parasha from Sefaria API.

    Args:
        diaspora: If True, use diaspora calendar (default)

    Returns:
        Parasha object or None if fetch fails
    """
    url = "https://www.sefaria.org/api/calendars"

    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
    except (urllib.error.URLError, json.JSONDecodeError) as e:
        print(f"Error fetching from Sefaria API: {e}")
        return None

    # Find the Parashat Hashavua entry
    parasha_entry = None
    for item in data.get("calendar_items", []):
        if item.get("title", {}).get("en") == "Parashat Hashavua":
            parasha_entry = item
            break

    if not parasha_entry:
        print("Could not find Parashat Hashavua in calendar")
        return None

    # Extract parasha information
    title = parasha_entry.get("displayValue", {})
    ref = parasha_entry.get("ref", "")
    description = parasha_entry.get("description", {}).get("en", "")

    # Get aliyot if available
    aliyot = []
    extra_details = parasha_entry.get("extraDetails", {})
    if "aliyot" in extra_details:
        aliyot = extra_details["aliyot"]

    # Determine the book from the reference
    book = ""
    if ref:
        book_name = ref.split()[0] if ref else ""
        book_map = {
            "Genesis": "Genesis",
            "Exodus": "Exodus",
            "Leviticus": "Leviticus",
            "Numbers": "Numbers",
            "Deuteronomy": "Deuteronomy",
        }
        book = book_map.get(book_name, "")

    return Parasha(
        title_en=title.get("en", ""),
        title_he=title.get("he", ""),
        ref=ref,
        description=description,
        aliyot=aliyot,
        book=book,
    )


# =============================================================================
# RESEARCH CACHE (research/{parasha}.yaml)
# =============================================================================

REPO_ROOT = Path(__file__).resolve().parent.parent
RESEARCH_DIR = REPO_ROOT / "research"
PROJECT_LOG = REPO_ROOT / "project.log"

SEFARIA_V3_TEXTS = "https://www.sefaria.org/api/v3/texts/"

# Openly licensed versions (checked on Sefaria 2026-10-05):
#   Metsudah Chumash is an Orthodox translation, CC-BY.
#   "Tanach with Nikkud" has vowels but no cantillation marks, Public Domain.
DEFAULT_EN_VERSION = "Metsudah Chumash, Metsudah Publications, 2009"
DEFAULT_HE_VERSION = "Tanach with Nikkud"

# Commentary text can be long; keep the cache readable
MAX_COMMENTARY_CHARS = 1500

# What to fetch for each parasha. Add a new entry to cache another parasha.
RESEARCH_PLANS = {
    "vayechi": {
        "verses": [
            "Genesis 47:28-31",  # 17 years in Egypt; "kindness and truth"
            "Genesis 48:1-2",    # Yosef brings his two sons
            "Genesis 48:8-12",   # Yaakov kisses and hugs them
            "Genesis 48:13-20",  # the crossed hands and the blessing
            "Genesis 49:1-2",    # Yaakov calls all his sons
            "Genesis 49:28",     # each one his own blessing
            "Genesis 49:29-33",  # Yaakov's death (teacher guide only)
            "Genesis 50:1-14",   # mourning and burial (teacher guide only)
            "Genesis 50:15-21",  # "Don't be afraid"
            "Genesis 50:22-26",  # Yosef's later years and death (teacher guide only)
            "Genesis 41:14",     # Yosef shaves (character design)
            "Genesis 41:42",     # Yosef's linen and gold chain (character design)
            "Genesis 41:50-52",  # Menashe is the firstborn
        ],
        "commentaries": [
            {"ref": "Rashi on Genesis 47:29", "fetch": True, "note": "Kindness and truth."},
            {"ref": "Rashi on Genesis 48:14", "fetch": True, "note": "Yaakov crossed his hands on purpose, wisely."},
            {"ref": "Rashi on Genesis 48:20", "fetch": True, "note": "The words families use to bless their children."},
            {"ref": "Rashi on Genesis 49:28", "fetch": True, "note": "Each son his own blessing, and all of them together."},
            {"ref": "Rashi on Genesis 50:16", "fetch": True, "note": "The brothers' message, for the sake of peace."},
            {"ref": "Rashi on Genesis 50:21", "fetch": True, "note": "Words that reach the heart."},
        ],
    },
    "bereshit": {
        "verses": [
            "Genesis 1:1-5",    # Day 1: light
            "Genesis 1:6-8",    # Day 2: sky
            "Genesis 1:9-13",   # Day 3: land, seas, plants
            "Genesis 1:14-19",  # Day 4: sun, moon, stars
            "Genesis 1:20-23",  # Day 5: fish and birds
            "Genesis 1:24-31",  # Day 6: animals and people
            "Genesis 2:1-3",    # Shabbat
            "Genesis 2:7",      # Adam formed from the earth
            "Genesis 2:15",     # to work it and guard it
            "Genesis 2:18-20",  # not good to be alone; naming the animals
            "Genesis 2:21-23",  # Chava is made from Adam's side
            "Genesis 3:1-7",    # the snake and the fruit (teacher guide only)
            "Genesis 3:20-21",  # Chava named; Hashem makes them clothes
        ],
        "commentaries": [
            {"ref": "Rashi on Genesis 1:1:1", "fetch": True,
             "note": "Why the Torah begins with creation: the whole world belongs to Hashem."},
            {"ref": "Ramban on Genesis 1:1", "fetch": False,
             "note": "Hashem created everything from nothing (yesh me'ayin) in 1:1; the earth was 'tohu va'vohu' "
                     "and the days then gave it form. Ref only: the comment is very long."},
            {"ref": "Rashi on Genesis 1:4:1", "fetch": True,
             "note": "The light of Day 1 was a special light, set aside for the righteous (Chagigah 12a)."},
            {"ref": "Rashi on Genesis 1:7:2", "fetch": True,
             "note": "Why the Torah doesn't say 'it was good' on Day 2: the waters were finished only on Day 3."},
            {"ref": "Rashi on Genesis 1:14:1", "fetch": True,
             "note": "The sun and moon were made on Day 1 and put in their place in the sky on Day 4 (Chagigah 12a)."},
            {"ref": "Kohelet Rabbah 7:13:1", "fetch": True,
             "note": "Hashem shows Adam the trees: 'do not ruin My world' (caring for the world)."},
            {"ref": "Sanhedrin 37a", "fetch": False,
             "note": "One person was created alone, so each person is like a whole world "
                     "(also Mishnah Sanhedrin 4:5). Ref only: the daf is long and mostly about courts."},
        ],
    },
    "purim": {
        # Megillat Esther is not in the Metsudah Chumash: use Sefaria's default English.
        "en_version": None,
        "verses": [
            "Esther 2:7",        # Mordechai raised Esther
            "Esther 2:10",       # Esther did not tell her people
            "Esther 2:17",       # the king made her queen
            "Esther 3:2-6",      # everyone bowed, Mordechai did not; Haman's chemah; his plan
            "Esther 4:11-16",    # going to the king uninvited; "who knows... for such a time"; 3-day fast
            "Esther 5:1-2",      # Esther goes in; the king holds out the golden scepter
            "Esther 7:3-6",      # Esther asks for her life and her people's
            "Esther 8:3-8",      # a king's decree cannot be undone
            "Esther 8:11",       # the Jews may stand up for their lives
            "Esther 8:16",       # light, joy, gladness, honor
            "Esther 9:1-2",      # the day turned around
            "Esther 9:20-22",    # feasting, joy, mishloach manot, matanot la'evyonim
        ],
        "commentaries": [
            {"ref": "Rashi on Esther 3:2:1", "fetch": True,
             "note": "Why Mordechai would not bow: Haman made himself into an idol (midrash)."},
            {"ref": "Chullin 139b", "fetch": False,
             "note": "'Where is Esther hinted at in the Torah? I will surely hide (haster astir) My face' "
                     "(Deut. 31:18): Hashem is hidden in the Megillah. Ref only."},
            {"ref": "Megillah 7a", "fetch": False,
             "note": "Mishloach manot = two portions of food to one person; matanot la'evyonim = gifts to "
                     "two poor people (Shulchan Aruch OC 694-695). Ref only."},
            {"ref": "Shulchan Arukh, Orach Chayim 690:17", "fetch": False,
             "note": "Rema: the custom of children making noise to 'blot out' Haman's name. Ref only."},
        ],
    },
}


class _TextOnly(HTMLParser):
    """Collect plain text from Sefaria HTML, dropping footnotes entirely."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0  # >0 while inside a footnote

    def handle_starttag(self, tag, attrs):
        classes = dict(attrs).get("class") or ""
        if tag in ("br", "img", "hr"):  # void tags: no end tag, so don't count depth
            if not self.skip_depth:
                self.parts.append(" ")
        elif self.skip_depth:
            self.skip_depth += 1
        elif "footnote" in classes:  # <sup class="footnote-marker"> and <i class="footnote">
            self.skip_depth = 1

    def handle_endtag(self, tag):
        if self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)


def clean_text(html_text: str) -> str:
    """Strip HTML tags and footnotes; collapse whitespace."""
    parser = _TextOnly()
    parser.feed(html_text or "")
    parser.close()
    return " ".join("".join(parser.parts).split())


def _flatten(text) -> list:
    """Sefaria returns a string for one verse and (nested) lists for ranges."""
    if isinstance(text, str):
        return [text]
    flat = []
    for item in text or []:
        flat.extend(_flatten(item))
    return flat


def _get_json(url: str, timeout: int = 30) -> dict:
    """Fetch a URL and parse JSON. Tests replace this function."""
    request = urllib.request.Request(url, headers={"User-Agent": "parasha-pack"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_text_v3(ref: str, en_version: str = None, he_version: str = None) -> Optional[dict]:
    """Fetch one ref (EN + HE) from Sefaria's v3 texts API.

    en_version / he_version are version titles; None means Sefaria's default.
    Returns a dict, or None (with a logged warning) if the request fails.
    """
    params = [("version", f"english|{en_version}" if en_version else "english"),
              ("version", f"hebrew|{he_version}" if he_version else "hebrew")]
    url = SEFARIA_V3_TEXTS + urllib.parse.quote(ref) + "?" + urllib.parse.urlencode(params)
    try:
        data = _get_json(url)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
        logger.warning(f"Sefaria fetch failed for {ref}: {e}")
        return None

    result = {"ref": data.get("ref", ref), "he_ref": data.get("heRef", "")}
    for version in data.get("versions", []):
        lang = version.get("language")
        if lang in ("en", "he") and lang not in result:
            result[lang] = [clean_text(t) for t in _flatten(version.get("text"))]
            result[f"{lang}_version"] = {"title": version.get("versionTitle", ""),
                                         "license": version.get("license", "")}
    if "en" not in result and "he" not in result:
        logger.warning(f"Sefaria returned no text for {ref} (warnings: {data.get('warnings')})")
        return None
    return result


def _shorten(lines: list) -> tuple:
    """Join commentary lines and cut at MAX_COMMENTARY_CHARS. Returns (text, truncated)."""
    text = " ".join(lines)
    if len(text) <= MAX_COMMENTARY_CHARS:
        return text, False
    return text[:MAX_COMMENTARY_CHARS].rsplit(" ", 1)[0] + " …", True


def fetch_parasha_research(parasha: str, verses: list = None, commentaries: list = None,
                           research_dir: Path = RESEARCH_DIR, refresh: bool = False) -> Optional[dict]:
    """Build (or load) the research cache for one parasha: key verses EN/HE + commentary pointers.

    Args:
        parasha: Parasha id, e.g. "bereshit" (cache file is research/{parasha}.yaml)
        verses: Refs like "Genesis 1:1-5". Defaults to RESEARCH_PLANS[parasha].
        commentaries: [{ref, note, fetch}] dicts. Defaults to RESEARCH_PLANS[parasha].
        research_dir: Where the cache lives
        refresh: Refetch even if a complete cache file exists

    Returns:
        The research dict, or None if nothing could be fetched (network down).
    """
    parasha = parasha.lower().strip()
    cache_path = Path(research_dir) / f"{parasha}.yaml"

    # Don't refetch if we already have a complete cache
    if cache_path.exists() and not refresh:
        with open(cache_path, "r", encoding="utf-8") as f:
            cached = yaml.safe_load(f)
        if not cached.get("incomplete"):
            logger.info(f"Using cached research: {cache_path}")
            return cached
        logger.info(f"Cache {cache_path.name} is incomplete; fetching again")

    plan = RESEARCH_PLANS.get(parasha, {})
    verses = verses if verses is not None else plan.get("verses", [])
    commentaries = commentaries if commentaries is not None else plan.get("commentaries", [])
    if not verses:
        logger.warning(f"No verses given or planned for {parasha}; nothing to fetch")
        return None

    missing = []
    verse_entries = []
    for ref in verses:
        text = fetch_text_v3(ref, plan.get("en_version", DEFAULT_EN_VERSION), DEFAULT_HE_VERSION)
        if text is None:
            missing.append(ref)
            continue
        verse_entries.append({"ref": text["ref"], "he_ref": text["he_ref"],
                              "en": text.get("en", []), "he": text.get("he", [])})
        versions = {"en": text.get("en_version"), "he": text.get("he_version")}
    logger.info(f"Sefaria: fetched {len(verse_entries)}/{len(verses)} verse refs for {parasha}")

    if not verse_entries:
        logger.warning(f"Sefaria: no verses fetched for {parasha}; cache not written")
        return None

    commentary_entries = []
    for item in commentaries:
        entry = {"ref": item["ref"], "note": item.get("note", "")}
        if item.get("fetch"):
            text = fetch_text_v3(item["ref"])
            if text is None:
                missing.append(item["ref"])
            else:
                for lang in ("en", "he"):
                    if text.get(lang):
                        entry[lang], truncated = _shorten(text[lang])
                        if truncated:
                            entry[f"{lang}_truncated"] = True
                        entry[f"{lang}_version"] = text.get(f"{lang}_version")
        commentary_entries.append(entry)
    logger.info(f"Sefaria: {len(commentary_entries)} commentary pointers for {parasha}")

    research = {
        "parasha": parasha,
        "source": "Sefaria (https://www.sefaria.org), v3 texts API",
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "versions": versions,
        "incomplete": bool(missing),
        "missing": missing,
        "verses": verse_entries,
        "commentaries": commentary_entries,
    }

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        f.write(f"# Research cache for {parasha}, generated by src/sefaria_client.py. "
                f"Refetch with: python3 sefaria_client.py research {parasha} --refresh\n")
        yaml.safe_dump(research, f, allow_unicode=True, sort_keys=False, width=100)
    logger.info(f"Wrote {cache_path}")
    return research


def _setup_logging() -> None:
    """INFO to the console, ERROR+ to project.log."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    error_file = logging.FileHandler(PROJECT_LOG, delay=True)
    error_file.setLevel(logging.ERROR)
    error_file.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
    logging.getLogger().addHandler(error_file)


if __name__ == "__main__" and len(sys.argv) >= 3 and sys.argv[1] == "research":
    _setup_logging()
    fetch_parasha_research(sys.argv[2], refresh="--refresh" in sys.argv)

elif __name__ == "__main__":
    # Test the API
    parasha = fetch_current_parasha()
    if parasha:
        print(f"Current Parasha: {parasha.title_en} ({parasha.title_he})")
        print(f"Reference: {parasha.ref}")
        print(f"Book: {parasha.book}")
        print(f"Description: {parasha.description[:200]}...")
    else:
        print("Could not fetch parasha")
