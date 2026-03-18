"""Convert NotebookLM quiz JSON exports to Anki decks.

Reads the quiz format exported by NotebookLM:
    {
      "title": "...",
      "questions": [{
        "question": "...",
        "answerOptions": [
          {"text": "...", "isCorrect": bool, "rationale": "..."},
          ...
        ],
        "hint": "optional hint"
      }]
    }

Each question becomes one Anki card:
  - Front: question text + options (A, B, C, D) + optional hint
  - Back: correct answer banner + all options with rationale

Usage:
    from nlm2anki.quiz_converter import convert_quiz

    deck = convert_quiz("quiz.json", theme="dark")
    genanki.Package([deck]).write_to_file("output.apkg")
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Optional

import genanki

from nlm2anki.enricher import enrich_html, safe_name, clean_title
from nlm2anki.themes import get_quiz_theme

# Fixed model ID for quiz notes — distinct from flashcard model.
_QUIZ_MODEL_ID = 1607392088

# Option labels: A through Z (more than enough for any quiz).
_LABELS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def create_quiz_model(css: str) -> genanki.Model:
    """Create a genanki Model for quiz (multiple-choice) notes.

    Uses a fixed model ID so all quiz .apkg files share the same
    note type in Anki.

    Args:
        css: CSS string including both base theme and quiz-specific styles.

    Returns:
        A genanki.Model with Question/Answer fields and a single template.
    """
    return genanki.Model(
        _QUIZ_MODEL_ID,
        'NotebookLM Quiz',
        fields=[{'name': 'Question'}, {'name': 'Answer'}],
        templates=[{
            'name': 'Quiz Card',
            'qfmt': '<div class="front">{{Question}}</div>',
            'afmt': (
                '<div class="front">{{Question}}</div>'
                '<hr id="answer">'
                '<div class="back">{{Answer}}</div>'
            ),
        }],
        css=css,
    )


def format_question_front(q: dict) -> str:
    """Generate the front HTML for a quiz card.

    Shows the question text followed by labeled options (A, B, C, ...)
    with neutral styling (no indication of which is correct).
    Includes a hint callout if available.

    Args:
        q: A single question dict from the NotebookLM quiz JSON.

    Returns:
        HTML string for the card front.
    """
    html = f'<div style="margin-bottom: 16px;">{enrich_html(q["question"])}</div>'
    html += '<div class="options">'

    for i, opt in enumerate(q.get('answerOptions', [])):
        label = _LABELS[i] if i < len(_LABELS) else str(i + 1)
        text = enrich_html(opt['text'])
        html += f'<div class="opt"><span class="opt-label">{label})</span> {text}</div>'

    hint = q.get('hint', '')
    if hint:
        html += f'<div class="hint">Hint: {enrich_html(hint)}</div>'

    html += '</div>'
    return html


def format_question_back(q: dict) -> str:
    """Generate the back HTML for a quiz card.

    Shows the correct answer in a highlighted banner, then all options
    with correct/wrong styling and their individual rationales.

    Args:
        q: A single question dict from the NotebookLM quiz JSON.

    Returns:
        HTML string for the card back.
    """
    correct_opts = [o for o in q.get('answerOptions', []) if o.get('isCorrect')]
    correct_text = correct_opts[0]['text'] if correct_opts else '?'

    html = f'<div class="correct-banner">{enrich_html(correct_text)}</div>'
    html += '<div class="options">'

    for i, opt in enumerate(q.get('answerOptions', [])):
        label = _LABELS[i] if i < len(_LABELS) else str(i + 1)
        text = enrich_html(opt['text'])
        is_correct = opt.get('isCorrect', False)
        css_class = 'opt opt-correct' if is_correct else 'opt opt-wrong'

        html += f'<div class="{css_class}">'
        html += f'<span class="opt-label">{label})</span> {text}'

        rationale = opt.get('rationale', '')
        if rationale:
            html += f'<div class="rationale">{enrich_html(rationale)}</div>'

        html += '</div>'

    html += '</div>'
    return html


def _generate_deck_id(deck_name: str) -> int:
    """Generate a deterministic deck ID from the deck name.

    Uses a different offset (4 billion) from flashcard decks to avoid
    collisions when both types share similar names.

    Args:
        deck_name: Full deck name string.

    Returns:
        Integer deck ID in a safe range for genanki.
    """
    digest = hashlib.md5(deck_name.encode()).hexdigest()
    return int(digest[:8], 16) % (10**9) + 4000000000


def convert_quiz_from_data(
    data: dict,
    deck_name: str,
    theme: str = "dark",
) -> genanki.Deck:
    """Convert quiz data (already parsed) into a genanki Deck.

    Args:
        data: Parsed JSON dict with "title" and "questions" keys.
        deck_name: Name for the Anki deck.
        theme: CSS theme name ("dark", "light", or "minimal").

    Returns:
        A genanki.Deck populated with quiz notes.

    Raises:
        ValueError: If no questions are found in the data.
    """
    questions = data.get('questions', [])
    title = data.get('title', 'NotebookLM Quiz')

    if not questions:
        raise ValueError(f"No questions found in data (title: {title})")

    css = get_quiz_theme(theme)
    model = create_quiz_model(css)

    deck_id = _generate_deck_id(deck_name)
    deck = genanki.Deck(deck_id, deck_name)

    for q in questions:
        front = format_question_front(q)
        back = format_question_back(q)

        if front and back:
            tag = safe_name(title).lower()[:30]
            note = genanki.Note(
                model=model,
                fields=[front, back],
                tags=['notebooklm', 'quiz', tag],
            )
            deck.add_note(note)

    return deck


def convert_quiz(
    json_path: str,
    deck_name: Optional[str] = None,
    theme: str = "dark",
) -> genanki.Deck:
    """Convert a NotebookLM quiz JSON file into a genanki Deck.

    Reads the JSON, auto-detects the title for the deck name if not
    provided, and returns a fully populated deck.

    Args:
        json_path: Path to the NotebookLM quiz JSON file.
        deck_name: Optional deck name override. If None, derives from
                   the JSON title as "NLM::Quiz::<cleaned title>".
        theme: CSS theme name ("dark", "light", or "minimal").

    Returns:
        A genanki.Deck ready to be packaged.

    Raises:
        FileNotFoundError: If json_path does not exist.
        ValueError: If the JSON contains no questions.
    """
    path = Path(json_path)
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if not deck_name:
        title = data.get('title', 'NotebookLM Quiz')
        clean = clean_title(title)
        deck_name = f"NLM::Quiz::{clean}"

    return convert_quiz_from_data(data, deck_name, theme)
