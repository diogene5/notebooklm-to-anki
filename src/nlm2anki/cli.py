"""Main CLI entry point for notebooklm-to-anki."""

import argparse
import json
import os
import sys
from pathlib import Path


def check_notebooklm_py():
    """Check if notebooklm-py is installed and return the module or None."""
    try:
        import notebooklm  # noqa: F811

        return notebooklm
    except ImportError:
        return None


def detect_json_type(data: dict) -> str:
    """Auto-detect whether JSON is flashcard or quiz format.

    Returns 'flashcard' if 'cards' key is present, 'quiz' if 'questions' key is present.
    """
    if "cards" in data:
        return "flashcard"
    elif "questions" in data:
        return "quiz"
    else:
        raise ValueError(
            "Cannot auto-detect type: JSON has neither 'cards' nor 'questions' key."
        )


def get_theme_css(theme: str) -> str:
    """Return CSS string for the given theme."""
    themes = {
        "dark": (
            ".card { background-color: #1e1e2e; color: #cdd6f4; "
            "font-family: 'Segoe UI', system-ui, sans-serif; font-size: 18px; "
            "padding: 20px; line-height: 1.6; }\n"
            "code { background-color: #313244; color: #a6e3a1; "
            "padding: 2px 6px; border-radius: 4px; font-size: 16px; }\n"
            ".correct { color: #a6e3a1; font-weight: bold; }\n"
            ".incorrect { color: #f38ba8; }\n"
            ".hint { color: #f9e2af; font-style: italic; margin-top: 12px; }\n"
            ".rationale { color: #94e2d5; margin-left: 16px; font-size: 15px; }"
        ),
        "light": (
            ".card { background-color: #eff1f5; color: #4c4f69; "
            "font-family: 'Segoe UI', system-ui, sans-serif; font-size: 18px; "
            "padding: 20px; line-height: 1.6; }\n"
            "code { background-color: #dce0e8; color: #40a02b; "
            "padding: 2px 6px; border-radius: 4px; font-size: 16px; }\n"
            ".correct { color: #40a02b; font-weight: bold; }\n"
            ".incorrect { color: #d20f39; }\n"
            ".hint { color: #df8e1d; font-style: italic; margin-top: 12px; }\n"
            ".rationale { color: #179299; margin-left: 16px; font-size: 15px; }"
        ),
        "minimal": (
            ".card { font-family: 'Segoe UI', system-ui, sans-serif; "
            "font-size: 18px; padding: 20px; line-height: 1.6; }\n"
            "code { background-color: #f0f0f0; padding: 2px 6px; "
            "border-radius: 4px; font-size: 16px; }\n"
            ".correct { font-weight: bold; }\n"
            ".hint { font-style: italic; margin-top: 12px; }\n"
            ".rationale { margin-left: 16px; font-size: 15px; }"
        ),
    }
    return themes.get(theme, themes["dark"])


def enrich_html(text: str) -> str:
    """Convert backtick-wrapped text to <code> tags and basic markdown."""
    import re

    # Convert `code` to <code>code</code>
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    # Convert **bold** to <b>bold</b>
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text


def load_categories(yaml_path: str | None) -> dict | None:
    """Load categories from a YAML file. Returns None if no path given."""
    if yaml_path is None:
        return None
    try:
        import yaml
    except ImportError:
        print("⚠️  PyYAML is required for category support. Install with: pip install pyyaml")
        return None
    path = Path(yaml_path)
    if not path.exists():
        print(f"⚠️  Categories file not found: {yaml_path}")
        return None
    with open(path) as f:
        return yaml.safe_load(f)


def categorize(title: str, categories: dict | None) -> str | None:
    """Return the category name for a given title, or None if no match."""
    if categories is None:
        return None
    title_lower = title.lower()
    for category, keywords in categories.items():
        if isinstance(keywords, list):
            for keyword in keywords:
                if keyword.lower() in title_lower:
                    return category
    return None


def build_deck_name(title: str, prefix: str, categories: dict | None) -> str:
    """Build Anki deck name like Prefix::Category::Title or Prefix::Title."""
    category = categorize(title, categories)
    if category:
        return f"{prefix}::{category}::{title}"
    return f"{prefix}::{title}"


def convert_flashcards(data: dict, theme: str, deck_prefix: str,
                       categories: dict | None):
    """Convert flashcard JSON to a genanki Deck."""
    import genanki
    import random

    title = data.get("title", "Untitled")
    deck_name = build_deck_name(title, deck_prefix, categories)
    deck_id = random.randrange(1 << 30, 1 << 31)
    model_id = random.randrange(1 << 30, 1 << 31)

    css = get_theme_css(theme)

    model = genanki.Model(
        model_id,
        f"NLM Flashcard - {title}",
        fields=[{"name": "Front"}, {"name": "Back"}],
        templates=[
            {
                "name": "Card 1",
                "qfmt": '<div class="card">{{Front}}</div>',
                "afmt": '<div class="card">{{FrontSide}}<hr id="answer">{{Back}}</div>',
            }
        ],
        css=css,
    )

    deck = genanki.Deck(deck_id, deck_name)

    for card in data.get("cards", []):
        front = enrich_html(card.get("front", ""))
        back = enrich_html(card.get("back", ""))
        note = genanki.Note(model=model, fields=[front, back])
        deck.add_note(note)

    return deck


def convert_quiz(data: dict, theme: str, deck_prefix: str,
                 categories: dict | None):
    """Convert quiz JSON to a genanki Deck."""
    import genanki
    import random

    title = data.get("title", "Untitled")
    deck_name = build_deck_name(title, deck_prefix, categories)
    deck_id = random.randrange(1 << 30, 1 << 31)
    model_id = random.randrange(1 << 30, 1 << 31)

    css = get_theme_css(theme)

    model = genanki.Model(
        model_id,
        f"NLM Quiz - {title}",
        fields=[{"name": "Question"}, {"name": "Answer"}],
        templates=[
            {
                "name": "Quiz Card",
                "qfmt": '<div class="card">{{Question}}</div>',
                "afmt": '<div class="card">{{FrontSide}}<hr id="answer">{{Answer}}</div>',
            }
        ],
        css=css,
    )

    deck = genanki.Deck(deck_id, deck_name)

    for q in data.get("questions", []):
        question_html = enrich_html(q.get("question", ""))

        # Build answer HTML with options and rationales
        answer_parts = []
        for opt in q.get("answerOptions", []):
            text = enrich_html(opt.get("text", ""))
            rationale = enrich_html(opt.get("rationale", ""))
            if opt.get("isCorrect"):
                answer_parts.append(
                    f'<div class="correct">✅ {text}</div>'
                    f'<div class="rationale">{rationale}</div>'
                )
            else:
                answer_parts.append(
                    f'<div class="incorrect">❌ {text}</div>'
                    f'<div class="rationale">{rationale}</div>'
                )

        hint = q.get("hint", "")
        if hint:
            answer_parts.append(f'<div class="hint">💡 {enrich_html(hint)}</div>')

        answer_html = "\n".join(answer_parts)
        note = genanki.Note(model=model, fields=[question_html, answer_html])
        deck.add_note(note)

    return deck


def convert_file(filepath: str, force_type: str | None, theme: str,
                 deck_prefix: str, categories: dict | None,
                 output_dir: str) -> str | None:
    """Convert a single JSON file and write .apkg. Returns output path or None."""
    path = Path(filepath)
    if not path.exists():
        print(f"⚠️  File not found: {filepath}")
        return None
    if path.suffix.lower() != ".json":
        print(f"⚠️  Skipping non-JSON file: {filepath}")
        return None

    try:
        with open(path) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"⚠️  Invalid JSON in {filepath}: {e}")
        return None

    # Determine type
    if force_type:
        json_type = force_type
    else:
        try:
            json_type = detect_json_type(data)
        except ValueError as e:
            print(f"⚠️  {e} ({filepath})")
            return None

    # Convert
    if json_type in ("flashcard", "flashcards"):
        deck = convert_flashcards(data, theme, deck_prefix, categories)
    elif json_type in ("quiz", "quizzes"):
        deck = convert_quiz(data, theme, deck_prefix, categories)
    else:
        print(f"⚠️  Unknown type '{json_type}' for {filepath}")
        return None

    import genanki

    title = data.get("title", path.stem)
    safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)
    out_path = Path(output_dir) / f"{safe_title}.apkg"
    genanki.Package(deck).write_to_file(str(out_path))
    return str(out_path)


def cmd_flashcards(args):
    """Handle the 'flashcards' subcommand."""
    nlm = check_notebooklm_py()
    if nlm is None:
        print(
            "❌ notebooklm-py is not installed.\n"
            "   Install with: pip install notebooklm-to-anki[nlm]\n"
            "   Or directly:  pip install notebooklm-py"
        )
        sys.exit(1)

    categories = load_categories(args.categories)
    os.makedirs(args.output_dir, exist_ok=True)

    print("📥 Connecting to NotebookLM...")
    try:
        client = nlm.NotebookLM()
        notebooks = client.get_notebooks()
    except Exception as e:
        print(f"❌ Failed to connect to NotebookLM: {e}")
        sys.exit(1)

    if args.notebook:
        notebooks = [nb for nb in notebooks if nb.id == args.notebook]
        if not notebooks:
            print(f"⚠️  Notebook with id '{args.notebook}' not found.")
            sys.exit(1)

    converted = 0
    for nb in notebooks:
        print(f"📥 Downloading flashcards from: {nb.title}")
        try:
            data = nb.get_cards()
            json_data = {"title": nb.title, "cards": data}
            out = convert_file_from_data(
                json_data, "flashcard", args.theme, args.deck_prefix,
                categories, args.output_dir, nb.title
            )
            if out:
                print(f"✅ Created: {out}")
                converted += 1
        except Exception as e:
            print(f"⚠️  Failed for '{nb.title}': {e}")

    print(f"\n✅ Done! Converted {converted} notebook(s).")


def cmd_quizzes(args):
    """Handle the 'quizzes' subcommand."""
    nlm = check_notebooklm_py()
    if nlm is None:
        print(
            "❌ notebooklm-py is not installed.\n"
            "   Install with: pip install notebooklm-to-anki[nlm]\n"
            "   Or directly:  pip install notebooklm-py"
        )
        sys.exit(1)

    categories = load_categories(args.categories)
    os.makedirs(args.output_dir, exist_ok=True)

    print("📥 Connecting to NotebookLM...")
    try:
        client = nlm.NotebookLM()
        notebooks = client.get_notebooks()
    except Exception as e:
        print(f"❌ Failed to connect to NotebookLM: {e}")
        sys.exit(1)

    if args.notebook:
        notebooks = [nb for nb in notebooks if nb.id == args.notebook]
        if not notebooks:
            print(f"⚠️  Notebook with id '{args.notebook}' not found.")
            sys.exit(1)

    converted = 0
    for nb in notebooks:
        print(f"📥 Downloading quiz from: {nb.title}")
        try:
            data = nb.get_quiz()
            json_data = {"title": nb.title, "questions": data}
            out = convert_file_from_data(
                json_data, "quiz", args.theme, args.deck_prefix,
                categories, args.output_dir, nb.title
            )
            if out:
                print(f"✅ Created: {out}")
                converted += 1
        except Exception as e:
            print(f"⚠️  Failed for '{nb.title}': {e}")

    print(f"\n✅ Done! Converted {converted} notebook(s).")


def convert_file_from_data(data: dict, json_type: str, theme: str,
                           deck_prefix: str, categories: dict | None,
                           output_dir: str, title: str) -> str | None:
    """Convert a data dict directly (no file) and write .apkg."""
    import genanki

    if json_type in ("flashcard", "flashcards"):
        deck = convert_flashcards(data, theme, deck_prefix, categories)
    else:
        deck = convert_quiz(data, theme, deck_prefix, categories)

    safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)
    out_path = Path(output_dir) / f"{safe_title}.apkg"
    genanki.Package(deck).write_to_file(str(out_path))
    return str(out_path)


def cmd_convert(args):
    """Handle the 'convert' subcommand."""
    categories = load_categories(args.categories)
    os.makedirs(args.output_dir, exist_ok=True)

    target = Path(args.path)

    if target.is_dir():
        files = sorted(target.glob("*.json"))
        if not files:
            print(f"⚠️  No JSON files found in {target}")
            sys.exit(1)
        print(f"📂 Found {len(files)} JSON file(s) in {target}")
    elif target.is_file():
        files = [target]
    else:
        print(f"❌ Path not found: {target}")
        sys.exit(1)

    converted = 0
    for f in files:
        print(f"🔄 Converting: {f.name}")
        out = convert_file(
            str(f), args.type, args.theme, args.deck_prefix,
            categories, args.output_dir
        )
        if out:
            print(f"✅ Created: {out}")
            converted += 1

    print(f"\n✅ Done! Converted {converted}/{len(files)} file(s).")


def _add_global_flags(parser: argparse.ArgumentParser):
    """Add global flags to a parser (used on both parent and subparsers)."""
    parser.add_argument(
        "--output-dir", default=".",
        help="Output directory for .apkg files (default: current directory)"
    )
    parser.add_argument(
        "--theme", choices=["dark", "light", "minimal"], default="dark",
        help="Card theme (default: dark)"
    )
    parser.add_argument(
        "--categories", default=None,
        help="Path to categories YAML file for organizing decks"
    )
    parser.add_argument(
        "--deck-prefix", default="NLM",
        help='Deck name prefix (default: "NLM", e.g. cards go to "NLM::Title")'
    )


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="nlm2anki",
        description="Convert Google NotebookLM flashcards and quizzes to Anki decks.",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # flashcards subcommand
    flash_parser = subparsers.add_parser(
        "flashcards", help="Download and convert flashcards from NotebookLM"
    )
    _add_global_flags(flash_parser)
    flash_group = flash_parser.add_mutually_exclusive_group(required=True)
    flash_group.add_argument("--all", action="store_true", help="Process all notebooks")
    flash_group.add_argument("--notebook", type=str, help="Notebook ID to process")
    flash_parser.set_defaults(func=cmd_flashcards)

    # quizzes subcommand
    quiz_parser = subparsers.add_parser(
        "quizzes", help="Download and convert quizzes from NotebookLM"
    )
    _add_global_flags(quiz_parser)
    quiz_group = quiz_parser.add_mutually_exclusive_group(required=True)
    quiz_group.add_argument("--all", action="store_true", help="Process all notebooks")
    quiz_group.add_argument("--notebook", type=str, help="Notebook ID to process")
    quiz_parser.set_defaults(func=cmd_quizzes)

    # convert subcommand
    convert_parser = subparsers.add_parser(
        "convert", help="Convert local JSON file(s) to Anki decks"
    )
    _add_global_flags(convert_parser)
    convert_parser.add_argument(
        "path", help="Path to a JSON file or directory of JSON files"
    )
    convert_parser.add_argument(
        "--type", choices=["flashcard", "quiz"], default=None,
        help="Force content type (default: auto-detect)"
    )
    convert_parser.set_defaults(func=cmd_convert)

    return parser


def main():
    """Main entry point."""
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
