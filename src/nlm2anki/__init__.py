"""nlm2anki — Convert NotebookLM exports (flashcards & quizzes) to Anki .apkg files."""

__version__ = "0.1.0"

from nlm2anki.converter import convert_flashcards, convert_flashcards_from_data
from nlm2anki.quiz_converter import convert_quiz, convert_quiz_from_data
from nlm2anki.enricher import enrich_html, safe_name, clean_title
from nlm2anki.themes import get_theme, get_quiz_theme
from nlm2anki.categorizer import load_categories, categorize, group_by_category

__all__ = [
    "convert_flashcards",
    "convert_flashcards_from_data",
    "convert_quiz",
    "convert_quiz_from_data",
    "enrich_html",
    "safe_name",
    "clean_title",
    "get_theme",
    "get_quiz_theme",
    "load_categories",
    "categorize",
    "group_by_category",
]
