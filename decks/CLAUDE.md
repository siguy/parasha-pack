# Decks Directory Documentation

Each subdirectory contains a complete card deck for one Torah portion (parasha) or holiday.

## Directory Structure

```
decks/
├── CLAUDE.md           # This file
├── bereshit/           # The v3 reference example (sequence deck, 13 cards)
│   ├── deck.json       # All card data (assembled from pipeline/; never hand-edit)
│   ├── feedback.json   # Review comments (drafted by the Editor)
│   ├── pipeline/       # One YAML per agent: 00-series … 06-editor
│   ├── raw/            # AI-generated images (scene only, NO text), 1792x2400 at 2K
│   │   ├── story_1.png …
│   │   ├── drafts/            # 1K drafts {card}_d1.png, _d2.png + contact sheet (runners-up kept)
│   │   ├── generations.jsonl  # Generation log (append-only provenance)
│   │   └── prompts/           # Full assembled prompts (human-readable sidecars)
│   ├── images/         # Card fronts from the Card Designer (gitignored for Bereshit; rebuild with export)
│   ├── backs/          # Teacher backs from the Card Designer (gitignored for Bereshit)
│   ├── print/          # bereshit-letter.pdf, bereshit-5x7.pdf, bereshit-guide.pdf, previews/
│   ├── extras.yaml     # Extras data (vocab, bingo, I-spy, ...)
│   ├── guide.yaml      # Booklet-only text (how to use, family letter)
│   └── extras/         # Extras PDFs, art/, items/, previews/
├── purim/              # v3 holiday deck (12 cards); same layout, no extras/guide yet
│   └── references/     # Legacy per-deck refs (manifest.json, style_hero.png); characters now in characters/
└── archive/            # beshalach, mishpatim, terumah, tetzaveh, yitro (older formats; Terumah is v3)
```

## Image Flow

1. **AI generates to `raw/`**: scene-only images, no text baked in. `build_generation_prompt()` adds style,
   safety, composition and rules at generation time.
2. **`python3 src/deck.py export {id}`**: the Card Designer reads this folder directly, adds the text, and writes
   `images/`, `backs/` (PNG) and `print/` (PDF).

## Creating a New Deck

`python3 src/deck.py new [id]` starts the folder, `check <id>` merges `pipeline/*.yaml` into deck.json and
validates it, `export <id>` prints it. Steps, owners and commands: `agents/AGENT_PIPELINE.md`. Worked example:
`decks/bereshit/pipeline/`.

## deck.json Structure (v3)

The full rules live in [`schemas/deck.v3.schema.json`](../schemas/deck.v3.schema.json).
`decks/bereshit/deck.json` is the reference example. The Card Designer only reads v3; older decks have to be
rebuilt through the pipeline.

```json
{
  "id": "bereshit",
  "version": "3.0",
  "parasha_en": "Bereshit",
  "parasha_he": "בְּרֵאשִׁית",
  "holiday": false,
  "ref": "Genesis 1:1–6:8",
  "value": { "en": "Caring for the world", "he": "…", "kid_phrase": "caring for Hashem's world", "gesture": "…" },
  "palette": ["#1E3A5F", "#E0A526", "#4F9A4A", "#9BD7F5", "#FFF4D6"],
  "web_theme": { "primary": "#1E3A5F", "secondary": "#4F9A4A", "accent": "#E0A526", "wash": "#FFF8E7" },
  "story_world": "The newly created world and Gan Eden…",
  "week_plan": [ { "day": 1, "label": "This card + Story 1", "cards": ["anchor_1", "story_1"] } ],
  "cards": [ … ]
}
```

- `value.en` is printed in the pill on every back. `value.kid_phrase` is how we say it to children.
- `palette` (5 colors) colors the placeholder fronts and, later, the art prompts. `web_theme` is for the hub.
- `week_plan` is printed as the THIS WEEK strip on the anchor back.

## Card Structure (v3)

Every card has the same shape. Card types: `anchor`, `spotlight`, `story`, `connection`,
`tradition`, `power_word`, `home`.

```json
{
  "card_id": "story_1",
  "card_type": "story",
  "title_en": "Day 1: Light",
  "title_he": "יוֹם אֶחָד",
  "characters_in_scene": [],
  "image_prompt": "Scene only: no style, text or layout rules",
  "image_path": "raw/story_1.png",
  "sequence_number": 1,
  "text_ref": "Genesis 1:3-5",
  "key_hebrew": "יְהִי אוֹר",
  "exclude": ["sun disc, moon or stars", "animals or people"],
  "hebrew_keyword": { "word": "אוֹר", "translit": "OR", "meaning": "light" },
  "back": {
    "objective": "Day 1: Hashem made light",
    "say": "**Hashem said, \"Let there be light!\"** [Fists, then open wide]\n**And Hashem saw it was… TOV!** [Thumbs up!]",
    "ask": [ { "text": "What did Hashem make on Day 1?", "type": "recall" },
             { "text": "Show me light with your hands!", "type": "nonverbal" } ],
    "hebrew": { "word": "אוֹר", "translit": "OR", "meaning": "light", "gesture": "fists, then open wide" },
    "minutes": 3,
    "core": true,
    "transition": "But where would the sky go?",
    "guide_ref": { "page": 6 }
  },
  "guide": {
    "pshat": { "text": "…", "refs": ["Genesis 1:3"] },
    "sages": [ { "text": "Our Sages teach…", "source": "…" } ],
    "hard_questions": [ { "q": "…", "answer": "…", "redirect": "…" } ],
    "adapt": { "see": "…", "do": "…", "join": "…" },
    "extend": "…",
    "tip": "…"
  }
}
```

**`back`** is what is printed on the teacher side:

| Field | Printed as | Budget |
|---|---|---|
| `objective` | 🎯 goal line (may use `**bold**`) | ≤10 words |
| `say` | **SAY** block. `**bold**` = read aloud, `[cue]` = action chip, newline = line break | ≤50 words |
| `ask[]` | **ASK** list. `type`: `recall`, `wh`, `open`, `distancing`, `nonverbal` (nonverbal gets a ✋ marker) | ≤2 questions, ≤12 words each |
| `hebrew` | Hebrew strip: word, translit, "meaning" (note), ✋ gesture | |
| `minutes`, `core` | header: "~5 min", "★ CORE" | |
| `transition` | footer, left ("▸ …") | |
| `guide_ref` | footer, right ("Guide p.6 · note") | |
| `title_he` | optional: Hebrew beside the back title when it differs from the front | |

Type-specific extras inside `back`:

- **power_word:** `trio` — exactly 3 boxes `{big, line1, line2}` (word / gesture / fact)
- **connection:** `faces` — up to 4 of `happy, proud, calm, excited, scared, brave, sad, surprised` (drawn as SVG)
- **story:** `sequence_number` (card level, required) and `hebrew_keyword` (card level, front badge)
- **home:** the back is different: `objective`, `shabbat_question {en, he}`, `hebrew`, `try_at_home [{text, tag: "shabbat-friendly" | "before-shabbat"}]`, `transition`. No art needed: if `raw/home_1.png` is missing the Card Designer draws its own front.

**`guide`** is never printed on the card; it feeds the teacher guide booklet.

Word budgets are not enforced by the JSON schema; the validator checks them.
Bereshit and Purim pass with 0 errors. The archived Terumah deck was converted from v2, is over budget and
fails until it is rewritten (`todos/003`).

Optional fields used by the image pipeline: deck `story_world_setting` (`outdoor`|`indoor`),
card `style_plate` (`landscape`|`interior`|`object`|`classroom`) and card `continuity_ref`
(the card_id of an earlier card whose image is passed as a reference, e.g. story_2 → story_1).

## Validating a Deck

`python3 src/deck.py check {id}` validates after merging. To validate a deck.json without merging:
`python3 src/validate_deck.py decks/{id}/deck.json`. Errors must be fixed before export; warnings are worth
a look. List of checks: `src/CLAUDE.md`.

## Teacher Guide Page Map (`guide_layout.yaml`)

`guide_layout.yaml` (repo root) fixes the letter-size guide booklet's page for every card slot,
so "Guide p.N" on a back is the same for every deck of that kind. Each card's
`back.guide_ref.page` must match it (the validator checks).

| Slot | Standard (10 cards) | Holiday (12 cards) |
|---|---|---|
| cover / overview | p.1 / p.3 | p.1 / p.3 |
| anchor_1 (+ week plan) | p.2 | p.2 |
| spotlight_1–2 | p.4–5 | p.4–5 |
| story_1… | p.6–9 (4 stories) | p.6–8 (3 stories) |
| tradition_1–3 | — | p.9–11 |
| connection_1 | p.10 | p.12 |
| power_word_1 | p.11 | p.13 |
| hard questions / adaptations / extras index | p.12 / 13 / 14 | p.14 / 15 / 16 |
| family letter (+ home_1) | p.15 | p.17 |
| sources | p.16 | p.18 |

In a sequence deck every page after the stories moves down by the extra story cards
(`src/deck_pattern.py`): Bereshit's connection_1 is on p.13 and its booklet has 19 pages.

## Print Formats

Defined once in `card-designer/print_formats.json`:

| Format | Sheet | Card | Notes |
|---|---|---|---|
| `letter` (default) | 8.5×11" | 7.9×10.4" inside a 0.3" white margin | home/school printer, duplex, no cutting |
| `5x7` | 5.25×7.25" | 5×7" trim | print shop: 0.125" bleed in the card color, keep text 0.25" inside the trim |

The same components render both; all sizes are relative to the card width (`cqw`).

**Export guard.** The export stops (exit 1) and lists card id / side / format / px when a back's text section
overflows or any text sits outside the safe zone (letter: 0.3" from the sheet edge; 5x7: 0.25" inside the
trim). Shorten the text; don't shrink the font. Bypass flags: `card-designer/README.md`.

## Two Visual Worlds

Cards exist in one of two visual "worlds," injected automatically by `build_generation_prompt()`:

| World | Card Types | Source | Description |
|-------|-----------|--------|-------------|
| **Story World** | anchor, spotlight, story, power_word | `deck.json "story_world"` field | Historical/holiday setting, per-deck. E.g., ancient Persia for Purim. |
| **Modern World** | connection, tradition | `MODERN_WORLD_STYLE` in `image_prompts.py` | Modern Orthodox Jewish community. Same across all decks. |

The `story_world` field is a top-level string in deck.json describing the historical/geographic setting for the deck's story cards. The Torah Scholar determines this as part of research.

## Image Prompt Rules

Image prompts in deck.json should be **pure scene descriptions** — what to draw, not how to draw it.

**DO include:**
- Scene setting and characters
- Character appearance details (reinforces reference images)
- Emotional tone and mood
- Key visual elements

**DO NOT include:**
- Style instructions (`=== STYLE ===`) — injected automatically
- World/setting instructions (`=== WORLD ===`) — injected automatically from `story_world` or `MODERN_WORLD_STYLE`
- Safety rules (`=== RESTRICTIONS ===`) — injected automatically
- Composition guidance (`=== COMPOSITION ===`) — injected automatically
- Border/frame instructions — rendered by Card Designer
- Text rendering instructions — rendered by Card Designer
- Aspect ratio — handled by generation config

## Selective Character References

Each card includes `characters_in_scene` — a list of character keys whose identity reference images are loaded during generation. This prevents wrong characters from appearing (e.g., Haman in tradition cards).

| Card Type | characters_in_scene | Rationale |
|-----------|-------------------|-----------|
| Anchor | `[]` | Symbol only, no characters |
| Spotlight | `["character_key"]` | Single featured character |
| Story | `["char1", "char2"]` | Only characters depicted |
| Connection | `[]` | Generic children |
| Tradition | `[]` | Generic community |
| Power Word | `["character_key"]` | Character demonstrating word |

## Generation Provenance

Every image generation is tracked:

- **`raw/generations.jsonl`** — Append-only log. One JSON line per generation with card_id, timestamp, model, image_size, prompt_version, full_prompt, character_refs, references, output_file, success.
- **`raw/prompts/{card_id}.txt`** — Human-readable full assembled prompt. Overwritten each run (JSONL is the durable record).

To reproduce an image: find the entry in `generations.jsonl`, copy the `full_prompt`, and re-run with the same refs.

## Output Files

| File | Size | Purpose |
|------|------|---------|
| `raw/{card_id}.png` | 1792x2400 (2K, 3:4) | Scene-only AI image (no text) |
| `raw/drafts/{card_id}_d{n}.png` | 896x1200 (1K) | Cheap drafts; the runner-up stays here |
| `raw/generations.jsonl` | — | Generation provenance log |
| `raw/prompts/{card_id}.txt` | — | Full assembled prompt (debug) |
| `images/{card_id}.png` | 2375x3125 | Card front, letter card area @ 300 DPI (no paper margin) |
| `backs/{card_id}_back.png` | 2375x3125 | Teacher card back, letter @ 300 DPI |
| `images/5x7/…`, `backs/5x7/…` | 1500x2100 | Same, 5x7 trim size (`--format 5x7`) |
| `print/{id}-letter.pdf` | 8.5x11 pages | Duplex PDF: front1, back1, front2, back2… (flip on long edge) |
| `print/{id}-5x7.pdf` | 5.25x7.25 pages | Vendor PDF with 0.125" bleed |

PDFs are auto-shrunk after export by `scripts/compress_pdf.py` (JPEG q88, same pixel size; `--no-compress` to skip, or run it by hand on any PDF).

## feedback.json Structure

```json
{
  "deck_id": "purim",
  "review_date": "2026-10-06",
  "cards": [
    {
      "card_id": "spotlight_1",
      "status": "needs_revision",
      "feedback": [
        {
          "category": "visual",
          "comment": "Esther's crown should be more prominent",
          "priority": "medium",
          "resolved": false
        }
      ]
    }
  ],
  "global_feedback": "Overall style is good"
}
```

**Feedback categories:** visual, text, hebrew, educational, layout

**Priority levels:** low, medium, high

**Status values:** pending, needs_review, approved, needs_revision

The 06 Editor drafts this file (older decks have `parasha` + `deck_version` instead of `deck_id`).

## references/ Directory (legacy)

Characters now live in the shared library `characters/{key}/` (see `characters/README.md`), and
the series style comes from `style/plates/`. A deck's `references/` folder is only a fallback:
`manifest.json` entries are used (with a warning) for a character missing from the library, and
`style_hero.png` only when `style/plates/` is empty. Purim and the archived decks still have one.

## Printable Extras

`decks/{id}/extras.yaml` holds the extras data (vocab with nikud, bingo/I-spy/match/Listen & Do
settings), checked against `schemas/extras.schema.json`. Do not put it in deck.json.

```bash
python3 src/generate_items.py decks/bereshit        # item art -> items/shared/{id}/ or decks/{id}/extras/items/{id}/
python3 src/coloring.py decks/bereshit              # story line art (one AI edit per story card, once) -> extras/art/coloring/
python3 src/generate_activities.py decks/bereshit   # -> decks/{id}/extras/{bingo,ispy,match,listen_do,coloring,sequencing}.pdf
python3 src/build_guide.py decks/bereshit           # teacher guide booklet -> decks/{id}/print/{id}-guide.pdf
```

- `extras/art/` holds the two AI scenes (reused; re-measure Listen & Do `pos` boxes if regenerated)
- `extras/previews/` page-1 PNGs; `extras/build/` is scratch (gitignored)
- `decks/{id}/guide.yaml` holds the booklet-only text (how to use, family letter, extras index)
- Full guide: `docs/extras.md`
