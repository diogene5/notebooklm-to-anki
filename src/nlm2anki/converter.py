"""Convert NotebookLM flashcard JSON exports to Anki decks.

Reads the JSON format exported by NotebookLM:
    {"title": "...", "cards": [{"front": "...", "back": "..."}, ...]}

and produces genanki.Deck objects ready to be packaged as .apkg files.

Usage:
    from nlm2anki.converter import convert_flashcards

    deck = convert_flashcards("flashcards.json", theme="dark")
    genanki.Package([deck]).write_to_file("output.apkg")
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Optional

import genanki

from nlm2anki.enricher import enrich_html, safe_name, clean_title
from nlm2anki.themes import get_theme

# Fixed model ID ensures all scripts produce the same Anki note type.
# Changing this would create a separate model in Anki.
_FLASHCARD_MODEL_ID = 1607392077


def create_flashcard_model(css: str) -> genanki.Model:
    """Create a genanki Model for flashcard notes.

    Uses a fixed model ID so that all generated .apkg files share the
    same note type in Anki, making CSS updates apply globally.

    Args:
        css: CSS string for card styling.

    Returns:
        A genanki.Model with Front/Back fields and a single card template.
    """
    return genanki.Model(
        _FLASHCARD_MODEL_ID,
        'NotebookLM Import',
        fields=[{'name': 'Front'}, {'name': 'Back'}],
        templates=[{
            'name': 'Card 1',
            'qfmt': '<div class="front">{{Front}}</div>',
            'afmt': (
                '<div class="front">{{Front}}</div>'
                '<hr id="answer">'
                '<div class="back">{{Back}}</div>'
            ),
        }],
        css=css,
    )


def _generate_deck_id(deck_name: str) -> int:
    """Generate a deterministic deck ID from the deck name.

    Uses MD5 hash to produce a stable integer ID, ensuring the same
    deck name always maps to the same Anki deck.

    Args:
        deck_name: Full deck name string.

    Returns:
        Integer deck ID in a safe range for genanki.
    """
    digest = hashlib.md5(deck_name.encode()).hexdigest()
    return int(digest[:8], 16) % (10**9) + 3000000000


def convert_flashcards_from_data(
    data: dict,
    deck_name: str,
    theme: str = "dark",
) -> genanki.Deck:
    """Convert flashcard data (already parsed) into a genanki Deck.

    Args:
        data: Parsed JSON dict with "title" and "cards" keys.
        deck_name: Name for the Anki deck.
        theme: CSS theme name ("dark", "light", or "minimal").

    Returns:
        A genanki.Deck populated with notes.

    Raises:
        ValueError: If no cards are found in the data.
    """
    cards = data.get('cards', [])
    title = data.get('title', 'NotebookLM Import')

    if not cards:
        raise ValueError(f"No cards found in data (title: {title})")

    css = get_theme(theme)
    model = create_flashcard_model(css)

    deck_id = _generate_deck_id(deck_name)
    deck = genanki.Deck(deck_id, deck_name)

    for card in cards:
        front = enrich_html(card.get('front', ''))
        back = enrich_html(card.get('back', ''))

        if front and back:
            tag = safe_name(title).lower()[:30]
            note = genanki.Note(
                model=model,
                fields=[front, back],
                tags=['notebooklm', tag],
            )
            deck.add_note(note)

    return deck


def convert_flashcards(
    json_path: str,
    deck_name: Optional[str] = None,
    theme: str = "dark",
) -> genanki.Deck:
    """Convert a NotebookLM flashcard JSON file into a genanki Deck.

    Reads the JSON, auto-detects the title for the deck name if not
    provided, and returns a fully populated deck.

    Args:
        json_path: Path to the NotebookLM flashcard JSON file.
        deck_name: Optional deck name override. If None, derives from
                   the JSON title as "NLM::<cleaned title>".
        theme: CSS theme name ("dark", "light", or "minimal").

    Returns:
        A genanki.Deck ready to be packaged.

    Raises:
        FileNotFoundError: If json_path does not exist.
        ValueError: If the JSON contains no cards.
    """
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if not deck_name:
        title = data.get('title', 'NotebookLM Import')
        clean = re.sub(r'[^\w\s-]', '', title).strip()
        deck_name = f"NLM::{clean}"

    return convert_flashcards_from_data(data, deck_name, theme)
