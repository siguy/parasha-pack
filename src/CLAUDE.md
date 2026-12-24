# Source Code Documentation

Python modules for generating and managing Parasha Pack card decks. Run every command from the repo root.

## Module Overview

| Module | Purpose |
|--------|---------|
| `deck.py` | **The main command:** `new [id]`, `check <id>`, `export <id> [--format letter\|5x7]` |
| `generate_images.py` | Generate raw card images to `raw/`; assembles system prompt layers via `build_generation_prompt()` |
| `generate_references.py` | Generate identity sheet versions into `characters/{key}/` and `--accept` one |
| `style_config.py` | Loads `style/style_config.yaml` (style text, safety rules, composition, plates, limits, `prompt_version`) |
| `spend_ledger.py` | Records every image API call and refuses calls past the budget (`PP_SPEND_LEDGER`, `PP_BUDGET_USD`) |
| `validate_deck.py` | Check a v3 deck.json for mistakes (budgets, counts, characters, Hebrew nikud + gender, prompts, guide pages) |
| `hebrew_gender.yaml` | Masculine/feminine word pairs (+ fallback character genders) used by the validator's gender check |
| `image_prompts.py` | Names for the style constants read from `style/style_config.yaml` |
| `sefaria_client.py` | Sefaria API: current parasha, plus the `research/{parasha}.yaml` verse cache |
| `character_library.py` | Reads the shared `characters/{key}/character.yaml` library (single source of truth for characters) |
| `series.py` | Loads and validates `series.yaml` (the year plan) |
| `assemble_deck.py` | Merges `decks/{id}/pipeline/*.yaml` into `deck.json` after schema + cross-file checks, then runs `validate_deck.py`. `deck.py check` calls it; use it directly for `--dry-run` |
| `contact_sheet.py` | `make_contact_sheet(paths, labels, out_path, cols)`: labeled image grid for Image QA and identity reviews |
| `config.py` | Configuration constants (image model, sizes, prices `IMAGE_PRICE_USD`, draft/final sizes). Print sizes live in `card-designer/print_formats.json` |
| `extras_data.py` | Loads and checks `decks/{id}/extras.yaml` against `schemas/extras.schema.json` |
| `generate_items.py` | Item art for extras: color picture, line art (Gemini edit), cutout; reused once made |
| `generate_activities.py` | Extras PDFs (bingo, I-spy, match, Listen & Do, coloring, sequencing) via Jinja2 + Playwright |
| `deck_pattern.py` | Card counts and guide pages for standard, holiday and sequence decks |
| `bingo.py` | Fair bingo boards, chosen by simulating 2000 games (4-corners win rule) |
| `ispy.py` | Places item cutouts on the I-spy background in code, so counts are exact |
| `coloring.py` | Story-card line art for coloring pages + cut-grid geometry |
| `build_guide.py` | Letter teacher guide booklet, page by page from `guide_layout.yaml`, checked with pypdf |
| `build_pilot_kit.py` | Classroom pilot forms (`docs/pilot/`) |

Scripts outside `src/`: `scripts/compress_pdf.py` (shrinks PDF art as JPEG, same pixels) and
`scripts/sync_to_hub.py` (publishes decks to simonbrief-hub). Extras commands: `decks/CLAUDE.md`, `docs/extras.md`.

## deck.py

```bash
python3 src/deck.py new               # this week's parasha, from Sefaria's calendar
python3 src/deck.py new vayechi       # a named deck (its id in series.yaml)
python3 src/deck.py check vayechi     # assemble_deck + validate_deck; exit 1 on errors
python3 src/deck.py export vayechi    # check, then PNG fronts + backs + letter PDF
```

- `new` writes `decks/{id}/pipeline/00-series.yaml` from `series.yaml` (fields it can't know are `TBD`) and fills
  `research/{id}.yaml`. It never overwrites an existing `00-series.yaml`.
- `new` and `check` end by naming the next pipeline file to write.
- `export` runs the Card Designer exporter, which reads `decks/{id}/` directly.

---

## generate_images.py

Generates card images using Gemini API. Default model is Nano Banana 2 (`gemini-3.1-flash-image`); override with `GEMINI_IMAGE_MODEL` in `.env` (e.g. `gemini-3-pro-image`). Set resolution with `--size 512|1K|2K|4K` (default 2K; 3:4 at 2K = 1792x2400). The API returns JPEG, which `save_image_as_png()` re-encodes so `raw/*.png` files are real PNGs. `generate_references.py` uses the same helper and also accepts `--size`.

```bash
python3 src/generate_images.py decks/bereshit/deck.json                       # every card with art (skips home)
python3 src/generate_images.py decks/bereshit/deck.json --card spotlight_1    # one card
python3 src/generate_images.py decks/bereshit/deck.json --skip-existing       # only missing cards
python3 src/generate_images.py decks/bereshit/deck.json --card story_1 --no-refs       # no reference images
python3 src/generate_images.py decks/bereshit/deck.json --card story_1 --variants 3    # 3 variants of one card
python3 src/generate_images.py decks/bereshit/deck.json --card story_1 --draft         # 1K x2 -> raw/drafts/story_1_d1.png, _d2.png
python3 src/generate_images.py decks/bereshit/deck.json --final --from-draft decks/bereshit/raw/drafts/story_1_d2.png  # 2K final
python3 src/generate_images.py decks/bereshit/deck.json --card story_1 --edit-from decks/bereshit/raw/story_1.png      # change one detail
```

### Draft → final

`--draft` makes cheap 1K drafts (default 2 variants) in `raw/drafts/{card_id}_d{n}.png` and does not touch `image_path`. `--final --from-draft <file>` makes the 2K final at `raw/{card_id}.png` (card id read from the file name) and passes the chosen draft as a reference labeled "re-render this exact composition at full detail in the same style". No flag = 2K single image as before. Home cards have no art and are skipped.

### Spend ledger

`generate_image_nano_banana()` (used by both scripts) writes one line per real call to `$PP_SPEND_LEDGER` (`ts, branch, purpose, size, usd`; prices in `config.IMAGE_PRICE_USD`; failed calls are logged at $0 with a note). If `PP_BUDGET_USD` is set and the ledger total is at or above it, the call is refused before any network request and `{"refused": True}` is returned.

### Reference Image Integration

`assemble_references()` builds the reference list in a **fixed, labeled order**:

1. **Style plates** from `style/plates/` (1–2, max 3): `card.style_plate` override, else `plate_mapping` in `style_config.yaml` (connection/tradition → classroom, anchor/power_word → object, spotlight/story → deck `story_world_setting`: outdoor → landscape, indoor → interior, default landscape). The deck's `references/style_hero.png` is only a fallback when no plates exist. A card whose `style_plate` is `classroom` also gets the modern-world rules (kippot, modest modern dress), whatever its type. A prompt that still starts with `TODO` is refused before any API call.
2. **Draft composition** (only `--final --from-draft`).
3. **Continuity reference** — `card.continuity_ref`, a card_id (→ `raw/{id}.png`) or a path relative to the deck folder.
4. **Character identity sheets** — each key in `characters_in_scene`, library first, deck manifest fallback with a warning; at most 4 (`limits.max_character_refs`), extras dropped with an error in `project.log`.

Each image is preceded by an `Image N = <label>:` text part, and the prompt starts with a matching `=== REFERENCE IMAGES ===` block (e.g. "Image 3 = Adam identity sheet — match face, hair, clothing exactly"). Images over 1536px are shrunk to JPEG before sending (keeps requests under the 20 MB limit). `--no-hero` skips the plates; `--no-refs` sends no references (except an explicit `--from-draft`). `load_reference_images()` is kept as a thin wrapper for older callers.

### Variant Generation

`--variants N` generates N images per card, named `{card_id}_v{N}.png`. Each variant is logged separately in `generations.jsonl`. Selection workflow: pick the winner from `raw/`, rename to `{card_id}.png`, delete variants.

---

## generate_references.py

Makes identity sheets in the shared library from the character's locked `visual_anchors`: a 3-angle turnaround (front, 3/4, side) plus a row of 4 expressions (happy, curious, caring, surprised), plain light background, no text, 16:9, with a style plate (default `landscape`) as Image 1.

```bash
python3 src/generate_references.py --character adam --versions 2   # -> characters/adam/identity_v1.png, identity_v2.png
python3 src/generate_references.py --character adam --accept v2     # -> identity.png; others to alternates/; updates character.yaml
```

Version numbers never repeat (alternates are counted). The exact prompt is saved as `characters/{key}/identity_prompt.txt`.

---

## Prompt Assembly System

`build_generation_prompt()` in `generate_images.py` assembles all system layers at generation time:

All text comes from `style/style_config.yaml` (one source shared with the Visual Director and Image QA).

0. **Reference images** — numbered labels of every reference image, in send order
1. `STYLE_ANCHORS_V2` — children's illustration style, anatomy rules (unchanged Purim look)
2. **World style** — `MODERN_WORLD_STYLE` for connection/tradition cards (modern Orthodox community: named diverse mix, every boy in a kippah, girls never, megillah without twin rollers), or `story_world` from deck.json for all other cards. Adds `Deck palette accents: …` when deck.json has `palette`.
3. `SAFETY_PROMPT` — content restrictions (no God in human form, villains sulky/comic not scary, etc.)
4. Scene description — from deck.json, passed through unchanged
4a. **Character anchors** — `visual_anchor_text(key)` for each key in `characters_in_scene`, added automatically
4b. **Ref hint** — when character ref images are loaded, tells model to prioritize refs for appearance
5. `COMPOSITION_GUIDANCE[card_type]` — per-card-type cinematography + natural title area + central 90% + max 5 figures + simple ground plane
6. `COMPOSITION_SUFFIX` — universal no-border, no-text rules

### Generation Provenance

Every generation is logged to `raw/generations.jsonl` (append-only JSONL: card_id, timestamp, model, image_size, `prompt_version` (from style_config.yaml, now "v2.0"), full_prompt, character_refs, `references` (label + path of each reference image, in order), output_file, success). Full assembled prompts also saved to `raw/prompts/{card_id}.txt` for quick debugging.

### Selective Character References

Cards include a `characters_in_scene` field in deck.json that controls which character ref images are loaded. `load_reference_images()` filters by this list. Empty list `[]` = no refs loaded (for tradition/connection cards). `null`/absent = load all (backwards compatible).

### Style Plates (replace the per-deck style hero)

See `style/README.md`. `--no-hero` turns the plates off for A/B comparison.

### Card Type Composition

| Card Type | Subject Position | Open Space |
|-----------|-----------------|------------|
| Anchor | Center-low | Headroom above (for title) |
| Spotlight | Chest-up portrait, center | Headroom above, simple ground plane |
| Story | Action center-right | Headroom above, simple ground plane |
| Connection | Upper two-thirds | Simple floor/gradient below |
| Tradition | Center-low, grounded | Golden glow/warm haze above |
| Power Word | Center-low, heroic angle | Bright sky/light above |

Key files: `image_prompts.py` (constants), `generate_images.py` (`build_generation_prompt()`)

---

## validate_deck.py

A spell-checker for a whole deck. Run it from the repo root before generating
images or exporting (the export runs it for you):

```bash
python3 src/validate_deck.py decks/bereshit/deck.json            # readable report
python3 src/validate_deck.py decks/bereshit/deck.json --strict   # warnings fail too
python3 src/validate_deck.py decks/bereshit/deck.json --json     # for scripts
```

Exit code 1 when there are errors. Failing decks are logged to `project.log`.

| Check | Severity |
|---|---|
| JSON Schema (`schemas/deck.v3.schema.json`) | error |
| `back.objective` ≤10 words, `back.say` ≤50 spoken words (`[cue]` text not counted), cues ≤25 words, `back.ask` ≤2 × ≤12 words | error |
| Home card ≤70 English words | warning |
| 10 cards standard / 12 holiday, with the right count of each type (D1) | error |
| power_word has a `trio` | error |
| `characters_in_scene` keys exist in `characters/{key}/character.yaml` (or the deck's `references/manifest.json` until the library exists) | error |
| >4 characters on a card; a known character named in `image_prompt` but not listed | warning |
| Nikud on Hebrew vocabulary words (`back.hebrew.word`, `hebrew_keyword.word`) / on other Hebrew (`title_he`, `*_he`, `he`) | error / warning |
| `*_unpointed` copy equals the pointed text with nikud removed | error |
| **Gender:** masculine form on an all-female card or vice-versa (`hebrew_gender.yaml`), unless `back.hebrew.note` gives both forms | error |
| Transition mentions deck order ("first", "begins", "one more", "last card", "next card") | warning |
| Prompt not scene-only (`=== STYLE`, `=== COMPOSITION`, `22%`, "text", "letters", "border", "frame"; Star of David in the story world) | warning |
| God shown as a person ("God's face", "old man in the clouds"…) | error |
| `back.guide_ref.page` matches the card's slot in `guide_layout.yaml` | error |
| `distancing` questions outside connection/home cards; leftover `TODO` text; missing guide_ref | warning |

Character gender comes from `characters/{key}/character.yaml` (`gender:`) and falls
back to `known_character_genders` in `hebrew_gender.yaml`. Tests: `tests/test_validate_deck.py`
with fixtures in `tests/fixtures/`.

---

## sefaria_client.py

Sefaria API integration for Torah text and parasha data.

```python
parasha = fetch_current_parasha()
parasha.title_en      # "Yitro"
parasha.ref           # "Exodus 18:1-20:23"
parasha.border_color  # "#5c2d91"
```

### Research cache

`fetch_parasha_research(parasha, verses=None, commentaries=None)` fetches key verses (EN + HE) and
commentary pointers from Sefaria's v3 texts API and writes `research/{parasha}.yaml`. If the file
already exists (and is complete) it is reused, not refetched. Verses and commentaries default to
`RESEARCH_PLANS[parasha]`.

```bash
python3 src/sefaria_client.py research bereshit            # uses the cache if present
python3 src/sefaria_client.py research bereshit --refresh  # refetch
```

- English: Metsudah Chumash (CC-BY). Hebrew: Tanach with Nikkud (Public Domain, vowels without cantillation).
- HTML tags and footnotes are stripped (`clean_text()`). Commentary text is cut at 1500 characters.
- Network failure logs a warning and continues. A partly fetched cache is marked `incomplete: true` and is refetched next time; if nothing is fetched, no file is written.

---

## character_library.py

```python
from character_library import load_character, list_characters, identity_path, visual_anchor_text
load_character("abraham")["key"]      # "avraham" (aliases resolve)
identity_path("adam")                 # None until the identity sheet exists
visual_anchor_text("mordechai")       # "MORDECHAI: older man...; striped cream-and-brown cloth headwrap; ..."
```

Also `validate_character(dict)`. See `characters/README.md`.

---

## series.py

`series.yaml` (repo root) lists every deck: 4 fall holidays, 54 parshiyot by book, and 8 more
holidays placed with `before: <parasha id>`.

```bash
python3 src/series.py   # summary + validation
```

`year_order()` gives the teaching order. `validate_series()` checks unique ids, valid status/type,
middah from the `docs/policies/values-spine.md` table (or `TBD`), power word shape, and that no middah
repeats within 4 consecutive filled decks. `missing_characters()` lists character keys that still
need a `characters/` entry.

---

## Adding New Functionality

### Add a New Character

1. Create `characters/{key}/character.yaml` (copy an existing one; see `characters/README.md`)
2. Run `python3 -m pytest tests -q` to validate it

### Add a New Parasha to Research Database

1. Add a `RESEARCH_PLANS["{id}"]` entry in `sefaria_client.py` (verses + commentaries)
2. Fill in the deck's entry in `series.yaml` (`python3 src/series.py` to validate)
3. `python3 src/deck.py new {id}` fetches the verses into `research/{id}.yaml` (read by the Torah Scholar)
