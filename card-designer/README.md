# Parasha Pack Card Designer

A Next.js app that turns a v3 `deck.json` plus scene-only AI art into finished cards:
the title and badges on the front, the teacher script on the back. It exports PNGs
(for the web) and print-ready PDFs (for printing).

## Getting started

```bash
npm ci                      # first time only
npm run dev                 # http://localhost:3000
```

It reads decks straight from `../decks/` and `../decks/archive/`; there is nothing to copy. Open:

- `/` — list of every v3 deck
- `/bereshit` — every card, front and back, on letter paper
- `/bereshit?format=5x7` — the same cards on the 5x7 vendor sheet (with bleed)
- `/print/bereshit?format=letter` — one sheet per page (what the export uses)

Only **v3** decks load.

## Exporting

From the repo root, `python3 src/deck.py export bereshit [--format 5x7]` rebuilds deck.json, validates it and
writes everything. To call the exporter alone:

```bash
npm run export bereshit -- --backs --pdf         # PNG fronts + backs, and the duplex PDF (what deck.py runs)
npm run export bereshit -- --backs-only          # no flags = fronts only; add --format 5x7 for the vendor size
```

| Output | Where |
|---|---|
| PNG fronts / backs (letter) | `decks/<id>/images/<card>.png`, `decks/<id>/backs/<card>_back.png` (2375x3125, 300 DPI, card only) |
| PNG fronts / backs (5x7) | `decks/<id>/images/5x7/`, `decks/<id>/backs/5x7/` (1500x2100) |
| PDF | `decks/<id>/print/<id>-<format>.pdf`, pages front1, back1, front2, back2… |

**Printing the letter PDF:** double-sided, **flip on long edge**, "actual size" (not "fit to page").

**Export guard.** Before writing anything the export runs `src/validate_deck.py` (0 errors needed),
then measures every card on `/print/<id>`: a back whose text section overflows, or any text outside
the safe zone (letter 0.3" margin, 5x7 0.25" inside the trim), stops the export with card / side /
format / px. Shorten the text; don't shrink the font. `--skip-validate` and `--allow-overflow` bypass it.

**PDF size.** After a `--pdf` export, `scripts/compress_pdf.py` re-encodes the art as JPEG (q88, same
pixels, so print DPI is unchanged): ~57 MB → ~6 MB. `--no-compress` keeps lossless PNG art.

**Worktrees:** Turbopack refuses a `node_modules` symlink that points outside the project. In a git
worktree, copy it (`cp -cR` makes a cheap APFS clone) instead of symlinking.

The export starts a dev server if none is running. Set `CARD_DESIGNER_PORT=3117` to use another
port (useful when another checkout already runs a server on 3000, which would otherwise be reused).

## Print formats

`print_formats.json` is the single source of truth:

- `letter` (default): 8.5×11 sheet, card inside a 0.3" white margin, no bleed
- `5x7`: 5.25×7.25 sheet = 5×7 trim + 0.125" bleed (filled with the card color), 0.25" safe zone

## How it is built

```
app/
  page.tsx               deck list
  [deckId]/page.tsx      viewer (fronts + backs side by side, ?format=)
  print/[deckId]/page.tsx  one sheet per page; used for PDF and PNG export
  cards.css              all card styles (ported from docs/mockups/bereshit-v3.html)
  api/images/route.ts    serves art from the deck's folder
components/cards/
  CardFactory.tsx        picks front or back and puts it on a sheet
  CardFrame.tsx          the sheet of paper (letter margin or 5x7 bleed)
  CardFront.tsx          art + title band + type chip + story number + Hebrew badge
  CardBack.tsx           header, goal, SAY / ASK / Hebrew / extras, footer, for all 7 types
  icons.tsx              SVG type icons and feeling faces (no emoji)
lib/
  api.ts                 finds and loads v3 decks, marks which cards have art
  cardTypes.ts           per-type label, color, and back sections
  markup.ts              parses **bold**, [cue] and newlines in `say`
  formats.ts             reads print_formats.json
types/card.ts            v3 types (mirror schemas/deck.v3.schema.json)
scripts/export-deck.ts   Playwright PNG + PDF export
```

All sizes are in `cqw` (1% of the card's width), so one component renders correctly on
letter, on 5x7 and on screen. Cards without art get a gradient placeholder in the deck
palette; the home card draws its own front.

Long text is never clipped silently: an over-budget back fails the export guard (see above).
