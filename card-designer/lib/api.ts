/**
 * Loads v3 decks straight from ../decks/{deckId} (or ../decks/archive/{deckId}).
 *
 * Image flow:
 *   - AI generates scene-only art to raw/{card_id}.png
 *   - The Card Designer draws the title, badges and back on top in React
 *   - The export script saves PNGs to decks/{id}/images|backs and PDFs to decks/{id}/print
 */
import fs from 'fs/promises';
import path from 'path';
import { Deck, LoadedDeck } from '@/types/card';

const DECKS_DIR = path.join(process.cwd(), '..', 'decks');
const DECK_ROOTS = [DECKS_DIR, path.join(DECKS_DIR, 'archive')];

async function fileExists(filePath: string): Promise<boolean> {
  try {
    await fs.access(filePath);
    return true;
  } catch {
    return false;
  }
}

/** The folder holding this deck's deck.json, or null if there is none. */
export async function findDeckDir(deckId: string): Promise<string | null> {
  const safeId = deckId.replace(/[^a-zA-Z0-9_-]/g, '');
  if (!safeId) return null;
  for (const root of DECK_ROOTS) {
    if (await fileExists(path.join(root, safeId, 'deck.json'))) return path.join(root, safeId);
  }
  return null;
}

/** Returns the deck, or null if it does not exist. Throws if it is not a v3 deck. */
export async function getDeck(deckId: string): Promise<LoadedDeck | null> {
  const deckDir = await findDeckDir(deckId);
  if (!deckDir) return null;

  const deck: Deck = JSON.parse(await fs.readFile(path.join(deckDir, 'deck.json'), 'utf-8'));
  if (deck.version !== '3.0') {
    throw new Error(
      `${deckId}/deck.json is version ${deck.version ?? '?'}; the Card Designer only reads v3. ` +
        `Rebuild it with: python3 src/deck.py new ${deckId}`
    );
  }

  // Attach an image URL only when the art file really exists, so cards
  // without art can show a placeholder instead of a broken image.
  const cards = await Promise.all(
    deck.cards.map(async (card) => {
      const hasImage = await fileExists(path.join(deckDir, card.image_path));
      return { ...card, image_url: hasImage ? imageUrl(deckId, card.image_path) : null };
    })
  );
  return { ...deck, cards };
}

/** Ids of every v3 deck (older formats in decks/archive are skipped). */
export async function listDecks(): Promise<string[]> {
  const ids: string[] = [];
  for (const root of DECK_ROOTS) {
    for (const entry of await fs.readdir(root, { withFileTypes: true })) {
      const deckPath = path.join(root, entry.name, 'deck.json');
      if (!entry.isDirectory() || !(await fileExists(deckPath))) continue;
      const deck = JSON.parse(await fs.readFile(deckPath, 'utf-8'));
      if (deck.version === '3.0') ids.push(entry.name);
    }
  }
  return ids.sort();
}

export function imageUrl(deckId: string, imagePath: string): string {
  return `/api/images?${new URLSearchParams({ deck: deckId, path: imagePath })}`;
}
