"""Tests for notebooklm-to-anki converter functions."""

import json
import tempfile
from pathlib import Path

import pytest

from nlm2anki.cli import (
    categorize,
    convert_flashcards,
    convert_quiz,
    detect_json_type,
    enrich_html,
    get_theme_css,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict:
    """Load a JSON fixture file."""
    with open(FIXTURES_DIR / name) as f:
        return json.load(f)


class TestConvertFlashcards:
    def test_convert_flashcards(self):
        data = load_fixture("sample_flashcards.json")
        deck = convert_flashcards(data, "dark", "NLM", None)
        assert len(deck.notes) == 3

    def test_flashcard_deck_name(self):
        data = load_fixture("sample_flashcards.json")
        deck = convert_flashcards(data, "dark", "NLM", None)
        assert deck.name == "NLM::Git Basics"


class TestConvertQuiz:
    def test_convert_quiz(self):
        data = load_fixture("sample_quiz.json")
        deck = convert_quiz(data, "dark", "NLM", None)
        assert len(deck.notes) == 1

    def test_quiz_deck_name(self):
        data = load_fixture("sample_quiz.json")
        deck = convert_quiz(data, "dark", "NLM", None)
        assert deck.name == "NLM::Git Quiz"


class TestAutoDetect:
    def test_auto_detect_flashcard(self):
        data = {"cards": [], "title": "Test"}
        assert detect_json_type(data) == "flashcard"

    def test_auto_detect_quiz(self):
        data = {"questions": [], "title": "Test"}
        assert detect_json_type(data) == "quiz"

    def test_auto_detect_unknown(self):
        with pytest.raises(ValueError, match="Cannot auto-detect"):
            detect_json_type({"title": "Test"})


class TestThemeSelection:
    def test_dark_theme(self):
        css = get_theme_css("dark")
        assert isinstance(css, str)
        assert ".card" in css
        assert "#1e1e2e" in css

    def test_light_theme(self):
        css = get_theme_css("light")
        assert isinstance(css, str)
        assert ".card" in css
        assert "#eff1f5" in css

    def test_minimal_theme(self):
        css = get_theme_css("minimal")
        assert isinstance(css, str)
        assert ".card" in css


class TestEnrichHtml:
    def test_backtick_to_code(self):
        result = enrich_html("Use `git init` to start")
        assert "<code>git init</code>" in result

    def test_bold_conversion(self):
        result = enrich_html("This is **important**")
        assert "<b>important</b>" in result

    def test_no_markup(self):
        result = enrich_html("Plain text")
        assert result == "Plain text"


class TestCategorizer:
    def test_categorizer_with_yaml(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write("Programming:\n  - Git\n  - Python\nMedicine:\n  - ACLS\n")
            f.flush()
            import yaml

            with open(f.name) as rf:
                categories = yaml.safe_load(rf)

        assert categorize("Git Basics", categories) == "Programming"
        assert categorize("Python Tips", categories) == "Programming"
        assert categorize("ACLS Protocol", categories) == "Medicine"
        assert categorize("Random Topic", categories) is None

        Path(f.name).unlink()

    def test_categorizer_without_yaml(self):
        result = categorize("Git Basics", None)
        assert result is None
