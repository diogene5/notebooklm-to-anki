"""Categorize NotebookLM notebooks into thematic groups.

Supports loading category definitions from YAML files or using them
programmatically. Categories are matched by case-insensitive substring
search against notebook titles (and optionally filenames).

Usage:
    from nlm2anki.categorizer import load_categories, categorize, group_by_category

    cats = load_categories("categories.yaml")
    label = categorize("CS50 - Algorithms", categories=cats)
    groups = group_by_category(items, categories=cats)
"""

from typing import Optional


def load_categories(yaml_path: str) -> dict[str, list[str]]:
    """Load category definitions from a YAML file.

    Expected YAML format:
        Programming:
          - Python
          - Git
          - SQL
        Medicine:
          - ECG
          - Trauma

    Each top-level key is a category name, and its value is a list of
    patterns (case-insensitive substrings to match against titles).

    Args:
        yaml_path: Path to the YAML file.

    Returns:
        Dict mapping category names to lists of pattern strings.

    Raises:
        FileNotFoundError: If the YAML file does not exist.
        ImportError: If PyYAML is not installed.
    """
    try:
        import yaml
    except ImportError:
        raise ImportError(
            "PyYAML is required for loading category files. "
            "Install it with: pip install pyyaml"
        )

    with open(yaml_path, 'r', encoding='utf-8') as f:
        raw = yaml.safe_load(f)

    if not isinstance(raw, dict):
        raise ValueError(f"Expected a YAML mapping, got {type(raw).__name__}")

    categories: dict[str, list[str]] = {}
    for cat_name, patterns in raw.items():
        if isinstance(patterns, list):
            categories[str(cat_name)] = [str(p) for p in patterns]
        else:
            raise ValueError(
                f"Category '{cat_name}' must map to a list of patterns, "
                f"got {type(patterns).__name__}"
            )

    return categories


def categorize(
    title: str,
    filename: str = "",
    categories: Optional[dict[str, list[str]]] = None,
) -> str:
    """Determine the category of a notebook by its title.

    Performs case-insensitive substring matching against both the title
    and an optional filename (useful for quizzes, which often have
    generic titles but filenames containing the original notebook name).

    The first matching category wins (order depends on dict insertion
    order in Python 3.7+).

    Args:
        title: Notebook or quiz title.
        filename: Optional filename for fallback matching.
        categories: Dict of {category_name: [patterns]}. If None,
                    returns the title itself as the category.

    Returns:
        The matching category name, or the title itself if no categories
        are provided or no pattern matches.
    """
    if categories is None:
        return title

    search_text = f"{title} {filename}".lower()

    for cat_name, patterns in categories.items():
        for pattern in patterns:
            if pattern.lower() in search_text:
                return cat_name

    return title


def group_by_category(
    items: list[tuple[str, str]],
    categories: Optional[dict[str, list[str]]] = None,
) -> dict[str, list[tuple[str, str]]]:
    """Group (title, json_path) tuples by category.

    Args:
        items: List of (title, json_path) tuples to categorize.
        categories: Dict of {category_name: [patterns]}. If None,
                    all items are placed under a single group keyed
                    by a generic label.

    Returns:
        Dict mapping category names to lists of (title, json_path) tuples.
    """
    groups: dict[str, list[tuple[str, str]]] = {}

    if categories is None:
        groups["All"] = list(items)
        return groups

    for title, json_path in items:
        # Extract filename from path for fallback matching
        filename = json_path.rsplit("/", 1)[-1] if "/" in json_path else json_path
        cat = categorize(title, filename=filename, categories=categories)
        groups.setdefault(cat, []).append((title, json_path))

    return groups
