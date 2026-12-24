# Parasha Pack

Illustrated weekly Torah portion (parasha) and holiday card decks for preschool and kindergarten
classrooms (ages 4-6). Each deck has a picture front for the children and a short teacher script on
the back, plus printable extras (bingo, I-spy, coloring, ...) and a letter-size teacher guide booklet.

- **Standard deck:** 10 cards. **Holiday deck:** 12 cards. Both include a home card for families. When the
  story is a numbered list, each item gets a card (Bereshit's 7 days: 13 cards).
- **Default print:** 8.5x11 letter, one card per sheet, double-sided (flip on long edge) on a home or school printer.
- **Optional print:** 5x7 cards with bleed for a print shop.

Current decks: `decks/bereshit/` (with extras and guide), `decks/vayechi/` (with guide) and `decks/purim/`. Older decks are in `decks/archive/`.

## Quick start: make a new deck

```bash
# 0. Setup (once)
pip install -r requirements.txt && python -m playwright install chromium
(cd card-designer && npm ci)
source .env && export GEMINI_API_KEY                  # .env holds GEMINI_API_KEY (and HUB_DIR)
export PP_SPEND_LEDGER=/tmp/spend_ledger.jsonl PP_BUDGET_USD=5   # receipt + hard spending cap

# 1. Start the deck: writes decks/noach/pipeline/00-series.yaml and research/noach.yaml
python3 src/deck.py new noach                          # leave out "noach" for this week's parasha
#    (verses to fetch are listed per parasha in RESEARCH_PLANS, src/sefaria_client.py: add noach there first)

# 2. Finish 00-series, write 01-research … 03-content.yaml (agents 00-03; Simon approves 02b), then
python3 src/deck.py check noach                        # merge → deck.json, validate, name the next step

# 3. Write 05-visual.yaml (agent 05), check, then 2 cheap 1K drafts per card (repeat --card)
python3 src/deck.py check noach
python3 src/generate_images.py decks/noach/deck.json --card story_1 --draft
python3 src/contact_sheet.py decks/noach/raw/drafts/contact_sheet.png decks/noach/raw/drafts/*.png --cols 4

# 4. Pick drafts (agent 05b, Simon approves), make the 2K finals
python3 src/generate_images.py decks/noach/deck.json --final --from-draft decks/noach/raw/drafts/story_1_d2.png

# 5. Editor review (agent 06), then export and publish
python3 src/deck.py export noach                       # check + PNGs + letter PDF
python3 src/deck.py export noach --format 5x7          # optional, for a print shop
python3 scripts/sync_to_hub.py noach

# 6. Extras + guide (needs decks/noach/extras.yaml and guide.yaml)
python3 src/generate_items.py decks/noach && python3 src/coloring.py decks/noach && python3 src/generate_activities.py decks/noach
python3 src/build_guide.py decks/noach
```

Each agent's rules are in `agents/definitions/`; the full pipeline with every command is in
[agents/AGENT_PIPELINE.md](agents/AGENT_PIPELINE.md). `decks/bereshit/pipeline/` is a complete worked example.
Look at a deck on screen with `cd card-designer && npm run dev`. New characters need an identity sheet first (see `characters/README.md`).

## How it fits together

```
series.yaml ─► decks/{id}/pipeline/*.yaml ──► deck.py check ───► deck.json
                                                                   │
            style/plates + characters/ ─► generate_images.py ─► raw/*.png
                                                                   │
            deck.py export ─► card-designer (Next.js) ─► images/, backs/, print/*.pdf
                                                                   │
                                              scripts/sync_to_hub.py ─► simonbrief-hub
```

## Project structure

```
parasha-pack/
├── series.yaml          # year plan: every deck, its middah and power word
├── guide_layout.yaml    # teacher-guide page map ("Guide p.N" on each back)
├── characters/          # shared character library (one identity sheet per character)
├── style/               # style rules + style plates (the series look)
├── research/            # Sefaria verse cache
├── schemas/             # JSON Schemas: deck v3, extras, each pipeline step
├── agents/              # agent roles, pipeline, card/visual specs, rubrics, lessons
├── src/                 # Python: deck.py (the main command), images, extras, guide
├── scripts/             # compress_pdf.py, sync_to_hub.py
├── card-designer/       # Next.js app: draws the cards, exports PNG + PDF
├── templates/           # HTML templates for extras, guide and pilot forms
├── items/shared/        # item art reused by every deck's extras
├── decks/               # deck data, art and PDFs
├── docs/                # extras guide, policies, pilot kit, plans, mockups
├── todos/               # known problems, one file each
└── tests/               # pytest suite
```

## Card types

| Type | Standard | Holiday | Purpose |
|------|----------|---------|---------|
| Anchor | 1 | 1 | The week's big idea + week plan |
| Spotlight | 2 | 2 | A character with a clear emotion |
| Story | 4 | 3 | Key moments, told with gestures |
| Tradition | — | 3 | Holiday practices |
| Connection | 1 | 1 | "Have you ever...?" |
| Power Word | 1 | 1 | One Hebrew word with a gesture |
| Home | 1 | 1 | A Shabbat-table question for families |

## Printing

| | Letter (default) | 5x7 (vendor) |
|---|---|---|
| File | `decks/{id}/print/{id}-letter.pdf` | `decks/{id}/print/{id}-5x7.pdf` |
| Sheet | 8.5x11", card inside a 0.3" margin | 5.25x7.25" (0.125" bleed, 0.25" safe zone) |
| How | double-sided, **flip on long edge**, "actual size" | send to a print shop |

The teacher guide (`print/{id}-guide.pdf`) and the extras (`extras/*.pdf`) are letter size.
How to print and play each extra: [docs/extras.md](docs/extras.md).

## Image generation

Nano Banana 2 (`gemini-3.1-flash-image`) at 2K by default, 1K for drafts. Override the model with
`GEMINI_IMAGE_MODEL` in `.env`. Every call can be logged and capped with `PP_SPEND_LEDGER` and
`PP_BUDGET_USD`. Details: root `CLAUDE.md` and `src/CLAUDE.md`.

## Tests

```bash
python3 -m pytest tests -q
cd card-designer && npm test
```

## Safety rules

- NEVER depict God in human form (Hashem is only ever light)
- No graphic violence or death
- No scary monsters; villains are sulky or comic
- All characters dressed modestly
- Age-appropriate for 4-6 year olds

## License

Educational use only.
