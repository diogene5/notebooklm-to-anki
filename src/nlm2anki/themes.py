"""CSS themes for Anki cards generated from NotebookLM exports.

Provides three built-in themes (dark, light, minimal) plus extra CSS for
quiz-style multiple-choice cards. Themes control the visual appearance of
cards in both Anki desktop and AnkiMobile.

Usage:
    from nlm2anki.themes import get_theme, get_quiz_theme

    css = get_theme("dark")           # For flashcards
    css = get_quiz_theme("light")     # For quiz cards (theme + quiz extras)
"""

# ---------------------------------------------------------------------------
# DARK — "Terminal Scholar" / Catppuccin Mocha
# ---------------------------------------------------------------------------
# High-contrast dark theme inspired by Catppuccin Mocha color palette.
# Works well on desktop and mobile. Uses SF Pro / system font stack.

DARK = """\
.card {
  font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
  font-size: 15px; line-height: 1.6; text-align: left;
  color: #bac2de; background-color: #181825;
  padding: 28px 24px; max-width: 65ch; margin: 0 auto;
}
.front { font-size: 17px; font-weight: 600; line-height: 1.45; color: #cdd6f4; }
.back  { font-size: 15px; line-height: 1.65; color: #a6adc8; }
.back b, .back strong { color: #cdd6f4; font-weight: 600; }
code {
  font-family: "SF Mono", "Cascadia Code", "Fira Code", ui-monospace, monospace;
  font-size: 0.88em; color: #94e2d5;
  background: rgba(49,50,68,0.7); padding: 2px 7px;
  border-radius: 4px; border: 1px solid rgba(69,71,90,0.5);
}
pre {
  background: #11111b; padding: 16px 18px; border-radius: 8px;
  border: 1px solid rgba(49,50,68,0.8); overflow-x: auto; margin: 12px 0;
}
pre code {
  padding: 0; background: none; border: none;
  color: #a6e3a1; font-size: 13px; line-height: 1.7;
}
hr {
  border: none; height: 1px;
  background: linear-gradient(90deg, transparent 0%, #45475a 15%, #585b70 50%, #45475a 85%, transparent 100%);
  margin: 20px 0;
}
.source { font-size: 12px; color: #585b70; margin-top: 12px; font-style: italic; }
.nightMode .card { background-color: #181825; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
@media (max-width: 480px) { .card { padding: 22px 18px; } .front { font-size: 16px; } }
"""

# ---------------------------------------------------------------------------
# LIGHT — Same layout, light background
# ---------------------------------------------------------------------------
# Clean light theme using the same structure as DARK but with inverted colors.
# Background #f8f9fa, dark text #1e1e2e, code with light gray background.

LIGHT = """\
.card {
  font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
  font-size: 15px; line-height: 1.6; text-align: left;
  color: #1e1e2e; background-color: #f8f9fa;
  padding: 28px 24px; max-width: 65ch; margin: 0 auto;
}
.front { font-size: 17px; font-weight: 600; line-height: 1.45; color: #1e1e2e; }
.back  { font-size: 15px; line-height: 1.65; color: #4c4f69; }
.back b, .back strong { color: #1e1e2e; font-weight: 600; }
code {
  font-family: "SF Mono", "Cascadia Code", "Fira Code", ui-monospace, monospace;
  font-size: 0.88em; color: #1e66f5;
  background: #e6e9ef; padding: 2px 7px;
  border-radius: 4px; border: 1px solid #ccd0da;
}
pre {
  background: #e6e9ef; padding: 16px 18px; border-radius: 8px;
  border: 1px solid #ccd0da; overflow-x: auto; margin: 12px 0;
}
pre code {
  padding: 0; background: none; border: none;
  color: #40a02b; font-size: 13px; line-height: 1.7;
}
hr {
  border: none; height: 1px;
  background: linear-gradient(90deg, transparent 0%, #ccd0da 15%, #bcc0cc 50%, #ccd0da 85%, transparent 100%);
  margin: 20px 0;
}
.source { font-size: 12px; color: #9ca0b0; margin-top: 12px; font-style: italic; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
@media (max-width: 480px) { .card { padding: 22px 18px; } .front { font-size: 16px; } }
"""

# ---------------------------------------------------------------------------
# MINIMAL — Ultra-clean, high contrast, accessible
# ---------------------------------------------------------------------------
# White background, black text, monospace code, no decorative colors.
# Designed for maximum readability and accessibility (WCAG AA contrast).

MINIMAL = """\
.card {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
  font-size: 16px; line-height: 1.7; text-align: left;
  color: #000; background-color: #fff;
  padding: 24px 20px; max-width: 65ch; margin: 0 auto;
}
.front { font-size: 18px; font-weight: 600; line-height: 1.5; color: #000; }
.back  { font-size: 16px; line-height: 1.7; color: #222; }
.back b, .back strong { color: #000; font-weight: 700; }
code {
  font-family: ui-monospace, "Cascadia Code", "Fira Code", monospace;
  font-size: 0.9em; color: #000;
  background: #f0f0f0; padding: 2px 6px;
  border-radius: 0; border: 1px solid #ccc;
}
pre {
  background: #f0f0f0; padding: 16px; border-radius: 0;
  border: 1px solid #ccc; overflow-x: auto; margin: 12px 0;
}
pre code {
  padding: 0; background: none; border: none;
  color: #000; font-size: 14px; line-height: 1.7;
}
hr {
  border: none; height: 1px; background: #999; margin: 20px 0;
}
.source { font-size: 13px; color: #666; margin-top: 12px; font-style: italic; }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
@media (max-width: 480px) { .card { padding: 18px 14px; } .front { font-size: 17px; } }
"""

# ---------------------------------------------------------------------------
# QUIZ_EXTRA_CSS — Appended to any theme for quiz (multiple-choice) cards
# ---------------------------------------------------------------------------
# Styles for options list, correct/wrong indicators, rationale, hint callout,
# and the "correct answer" banner on the back of quiz cards.

QUIZ_EXTRA_CSS = """\
.options { margin: 16px 0 0; }
.opt {
  padding: 8px 12px; margin: 6px 0;
  border-radius: 6px; font-size: 14px; line-height: 1.5;
  border: 1px solid rgba(69,71,90,0.4);
  background: rgba(49,50,68,0.3);
}
.opt-label {
  font-weight: 600; color: #89b4fa;
  margin-right: 8px;
}
.opt-correct {
  border-color: rgba(166,227,161,0.6);
  background: rgba(166,227,161,0.08);
}
.opt-wrong {
  border-color: rgba(243,139,168,0.3);
  background: rgba(243,139,168,0.04);
  opacity: 0.8;
}
.rationale {
  font-size: 12.5px; color: #7f849c;
  margin-top: 4px; padding-left: 24px;
  line-height: 1.4;
}
.hint {
  background: rgba(137,180,250,0.06);
  border-left: 2px solid rgba(137,180,250,0.4);
  padding: 8px 12px; margin: 12px 0 0;
  border-radius: 0 6px 6px 0;
  font-size: 13px; color: #a6adc8;
}
.correct-banner {
  background: rgba(166,227,161,0.1);
  border: 1px solid rgba(166,227,161,0.3);
  border-radius: 8px; padding: 10px 14px;
  margin-bottom: 12px; font-weight: 600;
  color: #a6e3a1;
}
"""

# ---------------------------------------------------------------------------
# Registry and public API
# ---------------------------------------------------------------------------

_THEMES: dict[str, str] = {
    "dark": DARK,
    "light": LIGHT,
    "minimal": MINIMAL,
}


def get_theme(name: str = "dark") -> str:
    """Return the CSS string for a named theme.

    Args:
        name: Theme name — "dark", "light", or "minimal".
              Case-insensitive.

    Returns:
        Full CSS string for Anki card styling.

    Raises:
        ValueError: If the theme name is not recognized.
    """
    key = name.lower().strip()
    if key not in _THEMES:
        available = ", ".join(sorted(_THEMES))
        raise ValueError(f"Unknown theme '{name}'. Available: {available}")
    return _THEMES[key]


def get_quiz_theme(name: str = "dark") -> str:
    """Return theme CSS with quiz-specific styles appended.

    Combines the base theme with QUIZ_EXTRA_CSS for multiple-choice cards.

    Args:
        name: Theme name — "dark", "light", or "minimal".

    Returns:
        Combined CSS string (theme + quiz extras).
    """
    return get_theme(name) + QUIZ_EXTRA_CSS
