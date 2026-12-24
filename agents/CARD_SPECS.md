# Card Specifications

**Single source of truth for card types, counts, and structure.**

For visual styling, see [VISUAL_SPECS.md](VISUAL_SPECS.md).
For agent responsibilities, see [definitions/](definitions/).

---

## Card Types

| Type | Purpose | Energy |
|------|---------|--------|
| **Anchor** | Emotional entry point, deck theme | Calm |
| **Spotlight** | Character introduction | Medium |
| **Story** | Narrative moments + gestures | Varies |
| **Connection** | "Have you ever..." discussion | Calm |
| **Power Word** | Hebrew vocabulary | Calm |
| **Home** | Shabbat-table question for families | Calm |
| **Tradition** (holiday decks only) | Ritual practice + participation | Calm |

---

## Card Counts (decision D1)

| Card Type | Standard (10 cards) | Holiday (12 cards) | Sequence (6 + N) |
|-----------|---------------------|--------------------|------------------|
| Anchor | 1 | 1 | 1 |
| Spotlight | 2 | 2 | 2 |
| Story | 4 | 3 | N (one per item, max ~10) |
| Tradition | — | 3 | — (3 on a holiday) |
| Connection | 1 | 1 | 1 |
| Power Word | 1 | 1 | 1 |
| Home | 1 | 1 | 1 |

A holiday deck swaps one story card for three tradition cards. The home card is part of the count.

**Sequence decks** (`deck_pattern: sequence`, `story_cards: N` in `series.yaml`): when the text itself
is a numbered list (the 7 days of creation, the Ten Commandments, the Mishkan items), each item gets its
own story card, numbered in text order (`sequence_number`). Bereshit is the first: 13 cards, Days 1–7 as
story_1..story_7. Each day's back adds one gesture and ends with a recap chant; each day's picture makes
that day's new creation the hero. Guide pages after the story pages move down by N − 4
(`src/deck_pattern.py`); the card backs' `Guide p.N` must match.

`src/assemble_deck.py` fails if the total is wrong for the pattern and warns if the mix differs;
`src/validate_deck.py` checks the counts and the guide pages.

**Text fidelity:** story cards cite `text_ref` (the verses they show) and carry `key_hebrew` (the exact
phrase from the research cache, with nikud), both from the Torah Scholar's text map. A card shows only
what its verses say (`in_text`); `exclude` lists what must stay out of the picture.

---

## Writing Rules by Type

Every card has the same shape (`schemas/deck.v3.schema.json`): teacher text lives in `back`, booklet text in
`guide`. See "Card Back Structure" below.

**Spotlight:** a villain card also gives the teaching moment (what we learn from the bad choice).

**Story** (actions go in `[cue]` chips):
- Must be gender-neutral ("give a royal wave" not "wave like a queen")
- Physical and doable in a classroom
- Connected to the emotional content

**Connection** (questions):
- Open-ended, not yes/no
- No "Question 1:" labels

**Tradition:**
- Calm energy (no high-energy roleplay prompts)
- Invitation format ("Can you...?" not commands)
- Always placed at the END of the deck, after the narrative
- Generic characters in illustrations unless story characters are doing the tradition

---

## Session Flow (5-day week)

Each deck is taught across a week of short circle times (`week_plan` in deck.json, 5 days, 1–3 cards a
day, home card on day 5). Cards marked **★ core** alone make a complete ~15-minute lesson when time is short.

```
Day 1: Anchor + Story 1 → Day 2: Story 2 + Spotlight → Day 3: Spotlight + Story 4
→ Day 4: Connection → Day 5: Story 3 / Power Word + Home

Sequence deck (Bereshit): Day 1: Anchor + Days 1–2 → Day 2: Days 3–4 → Day 3: Days 5–6 + Adam
→ Day 4: Chava + Connection → Day 5: Day 7 Shabbat + טוֹב + Home
```

**Energy arc:** calm hook → rising story → reflect (connection) → close (power word) → home.
Holiday decks put the tradition cards after the story, calm and inviting.

---

## Villain Portrayal

Antagonists are **misguided**, not scary:

| Character | Framing | Expression |
|-----------|---------|------------|
| Haman | "Felt jealous, made a bad choice" | Frustrated, pouty |
| Pharaoh | "Wouldn't listen, kept saying no" | Stubborn |
| Achashverosh | "Didn't think carefully" | Confused |

**Visual rules:** See [VISUAL_SPECS.md](VISUAL_SPECS.md#villain-visual-guidelines)

---

## Deck Types

### Parasha Approaches

| Type | Examples | Approach |
|------|----------|----------|
| Narrative | Yitro, Beshalach | Traditional story beats |
| Law-based | Mishpatim, Kedoshim | Rules as scenarios |
| Building | Terumah, Vayakhel | Contribution theme |
| Ritual | Vayikra, Tzav | Connect to modern practice |

### Holiday Approaches

| Type | Examples | Approach |
|------|----------|----------|
| Narrative-driven | Purim, Chanukah | Full story + traditions at end |
| Ritual-centered | Passover, Sukkot | Story context + heavy traditions |
| Thematic | Rosh Hashanah | Concepts + reflection + practices |

---

## Card Back Structure (SAY / ASK / HEBREW)

Design: `docs/mockups/bereshit-v3.html`. One `CardBack` component renders every type.
The teacher reads the back top to bottom:

| Part | Shows | Source field (`back.*`) | Budget |
|------|-------|-------------------------|--------|
| **Header** | type icon + label ("Story 1"), "~5 min", ★ CORE | `minutes`, `core` | |
| **Title** | English title + Hebrew | card `title_en`, `title_he` (or `back.title_he`) | |
| **Goal** | 🎯 objective + the deck value pill | `objective`, deck `value.en` | **≤10 words** |
| **SAY** | what to read aloud. **Bold** = say it; ▸ chips = do it | `say` (`**bold**`, `[cue]`, newline) | **≤50 words** |
| **ASK** | ? questions, ✋ for answers without words | `ask[] {text, type}` | **≤2 questions, ≤12 words each** |
| **HEBREW** | word · translit · "meaning" + ✋ gesture | `hebrew {word, translit, meaning, note?, gesture}` | |
| **Footer** | ▸ transition (left), Guide p.N (right) | `transition`, `guide_ref {page, note?}` | |

`ask[].type` is one of `recall`, `wh`, `open`, `distancing`, `nonverbal`.

### Sections by Card Type

| Card Type | Sections (top to bottom) |
|-----------|--------------------------|
| **Anchor** | SAY, ASK, THIS WEEK strip (deck `week_plan`) |
| **Spotlight** | SAY, ASK, HEBREW |
| **Story** | SAY, ASK, HEBREW |
| **Connection** | SAY, ASK, feeling faces (`back.faces`, drawn SVG, max 4) |
| **Tradition** | SAY, ASK, HEBREW |
| **Power Word** | trio boxes (`back.trio`, exactly 3), SAY, ASK |
| **Home** | AT THE SHABBAT TABLE, ASK (`shabbat_question` EN + HE), HEBREW, TRY AT HOME (`try_at_home`, tagged Shabbat-friendly / before Shabbat) |

Everything else (background, Sages, hard questions, adaptations, extensions, tips) goes in
`card.guide` and is printed in the teacher guide booklet, not on the card.

### Colors and Icons

Every type color passes WCAG AA (≥4.5:1) with white and on the cream back. Each type also has its
own icon so color is never the only cue. Source: `card-designer/lib/cardTypes.ts`.

| Type | Color | Icon |
|------|-------|------|
| Anchor | `#5B2D8E` | crown |
| Spotlight | `#7E601A` | star |
| Story | `#B83227` | open book |
| Connection | `#1F5FA8` | heart |
| Tradition | `#0E7470` | candle |
| Power Word | `#2D7A3A` | speech bubble |
| Home | `#A84B16` | house |

Long text is never clipped silently: the export guard fails when a back's text doesn't fit (shorten it, don't shrink the font).

---

## Card Format

AI generates scene-only images. Card Designer (React) renders text overlays and card backs.

- Image prompts in deck.json are **pure scene descriptions** (no style, no composition, no rules)
- `build_generation_prompt()` layers style, safety, composition, and rules at generation time
- Card Designer renders text overlay on fronts and teacher content on backs

### Output Files

| File | Size | Purpose |
|------|------|---------|
| `raw/{card_id}.png` | 3:4 | Scene-only AI image (no text) |
| `images/{card_id}.png` | 2375x3125 | Card front, letter @ 300 DPI (5x7: `images/5x7/`, 1500x2100) |
| `backs/{card_id}_back.png` | 2375x3125 | Teacher card back, letter @ 300 DPI (5x7: `backs/5x7/`) |
| `print/{deck}-{format}.pdf` | letter / 5x7 pages | Duplex print PDF, front1, back1, front2… |

Default card = **8.5×11 letter** (one sheet per card, duplex, 0.3" white margin). Optional
**5×7 vendor** target: 5.25×7.25" with 0.125" bleed and a 0.25" safe zone.

See [/decks/CLAUDE.md](../decks/CLAUDE.md) for a full JSON example.
