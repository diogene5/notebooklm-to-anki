"""Text enrichment utilities for converting plain text to formatted HTML.

NotebookLM exports flashcards and quizzes as plain text. Anki renders HTML
in note fields. This module bridges the gap by detecting common patterns
(backtick code, CLI commands, SQL keywords) and wrapping them with
appropriate HTML tags.
"""

import re


def enrich_html(text: str) -> str:
    """Convert plain text from NotebookLM into formatted HTML for Anki.

    Detected patterns:
        1. Markdown backticks (`code`) -> <code>code</code>
        2. Common CLI commands without backticks (git, ssh-keygen, pip, python, SQL)
        3. Anti-double-wrap: fixes <code><code>x</code></code> nesting

    Args:
        text: Plain text from NotebookLM export.

    Returns:
        HTML-enriched string ready for Anki fields.
    """
    # 1. Markdown backticks -> <code>
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)

    # 2. Known commands without backticks -> <code>
    cmd_patterns = [
        r'\b(git\s+\w+(?:\s+--?\w+)*)',   # git add, git commit --amend
        r'\b(ssh-keygen\b)',                # ssh-keygen
        r'\b(pip\s+install\s+\S+)',         # pip install genanki
        r'\b(python3?\s+\S+)',              # python3 script.py
        r'\b(SELECT\s+\w+)',               # SELECT column (SQL)
        r'\b(CREATE\s+\w+)',               # CREATE TABLE (SQL)
        r'\b(INSERT\s+\w+)',               # INSERT INTO (SQL)
    ]
    for pattern in cmd_patterns:
        text = re.sub(pattern, r'<code>\1</code>', text)

    # 3. Fix double-wrap (<code><code>x</code></code> -> <code>x</code>)
    text = text.replace('<code><code>', '<code>').replace('</code></code>', '</code>')

    return text


# Keep the original Portuguese name as an alias for backward compatibility
enriquecer_html = enrich_html


def safe_name(title: str) -> str:
    """Generate a filesystem-safe name from a title.

    Replaces any character that is not alphanumeric, underscore, or hyphen
    with an underscore. Limits to 50 characters and strips leading/trailing
    underscores.

    Args:
        title: Original title string.

    Returns:
        Sanitized string safe for use as a filename.
    """
    return re.sub(r'[^\w-]', '_', title)[:50].strip('_')


def clean_title(title: str) -> str:
    """Remove NotebookLM-specific prefixes from notebook titles.

    Strips common organizational prefixes that are useful inside NotebookLM
    but clutter Anki deck names:
        - [anything]       -> bracket tags
        - P2P_xxx_NN:      -> course codes
        - DS-CLI_N:        -> lesson numbers (keeps "DS-CLI: " prefix)
        - MBE_NN:          -> module codes (keeps "MBE: " prefix)

    Args:
        title: Raw notebook title from NotebookLM.

    Returns:
        Cleaned title suitable for Anki deck names.
    """
    # Remove [tags]
    title = re.sub(r'\[.*?\]\s*', '', title)
    # Remove P2P_xxx_NN: prefixes
    title = re.sub(r'P2P_\w+_\d+:\s*', '', title)
    # Remove DS-CLI numbering (keep "DS-CLI: " as context)
    title = re.sub(r'DS[-_]CLI[-_]?\d+:?\s*', 'DS-CLI: ', title)
    # Remove MBE_NN: numbering (keep "MBE: " as context)
    title = re.sub(r'MBE_\d+:\s*', 'MBE: ', title)
    return title.strip()


# Backward-compatible alias
limpar_titulo = clean_title
