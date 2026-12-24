# Tool: Card Designer (export → hub)

Not an agent: nobody makes judgment calls here. It is the print shop. Given an assembled `deck.json` and
final raw images, it renders the card fronts (text over the art) and the teacher backs, and writes PNGs
for the web and a duplex PDF for printing.

## Before you start

- `python3 src/deck.py check {id}` reports 0 errors.
- Every card has its final image at its `image_path` (usually `raw/{card_id}.png`, from Image QA picks).

## 1. Export

```bash
python3 src/deck.py export {id}                 # letter (default): PNG fronts + backs + duplex PDF
python3 src/deck.py export {id} --format 5x7    # optional vendor target (bleed + safe zone)
```

It re-runs `check` first, then the exporter, which reads `decks/{id}/` directly. For its other flags
(`--backs-only`, `--allow-overflow`, `--no-compress`) use `cd card-designer && npm run export {id} -- …`.

| Output | Where |
|--------|-------|
| Letter PNGs (300 DPI, card only) | `decks/{id}/images/{card}.png`, `decks/{id}/backs/{card}_back.png` |
| 5×7 PNGs | `decks/{id}/images/5x7/`, `decks/{id}/backs/5x7/` |
| Duplex PDF | `decks/{id}/print/{id}-letter.pdf` (or `-5x7.pdf`); pages front1, back1, front2… flip on long edge |

After writing a PDF the export runs `scripts/compress_pdf.py` (art re-encoded as JPEG q88, same pixels/DPI, ~57 MB → ~6 MB; best-effort, skip with `--no-compress`).

Formats come from `card-designer/print_formats.json`: **letter** = 8.5×11", 0.3" white margin, no bleed
(default, home/school printer); **5×7** = 5.25×7.25" with 0.125" bleed and a 0.25" safe zone (vendor print).
Every page is rendered from one route, `/print/{id}?format=…&side=…`, using `CardBack.tsx` for all back types.
The export **guard** then checks the layout: every back's text section
must fit and all text must sit inside the safe zone. A failure names card / side / format / px — shorten the
text (Content Writer), don't shrink the font. `--allow-overflow` bypasses it (rarely).

Preview while editing: `cd card-designer && npm run dev`, then `http://localhost:3000/{id}`.
If components changed, `rm -rf card-designer/.next` before exporting.

## 2. Hub sync

```bash
python3 scripts/sync_to_hub.py {id}     # HUB_DIR from .env, or --hub PATH
```
Runs the validator (errors stop the sync before anything is written; `--allow-invalid` overrides), writes `simonbrief-hub/app/parashapacks/decks/{id}.json`, WebP images to
`public/parashapacks/{id}/`, copies the teacher PDFs (cards, guide, extras) to its `materials/` folder, and updates `decks/index.json`. Run the export first. The hub is a separate repo with its own PR.

## Quality checks after export

- Text readable over the art (title band at the top, nikud not clipped, Hebrew badge not covering a face).
- No text baked into any raw image.
- PDF has 2 pages per card (20 standard / 24 holiday / 26 for Bereshit), in duplex order.
- Test-print one sheet double-sided: margins and front/back alignment.

## Escalates to

Visual Director (image problems), Content Writer (text too long), Simon (layout changes).
