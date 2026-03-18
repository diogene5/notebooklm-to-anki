"""Client for interacting with the NotebookLM CLI (notebooklm-py).

Wraps the `notebooklm` command-line tool to list notebooks, scan for
available artifacts (flashcards, quizzes), and download them as JSON.

Requires notebooklm-py to be installed and authenticated:
    pip install notebooklm-py
    notebooklm auth login

Usage:
    from nlm2anki.nlm_client import list_notebooks, scan_flashcards, download_flashcards

    if not check_nlm_installed():
        print("notebooklm CLI not found")

    notebooks = list_notebooks()
    fc = scan_flashcards(notebooks)
    path = download_flashcards(notebook_id, "output/")
"""

import json
import os
import shutil
import subprocess
from typing import Optional


def check_nlm_installed() -> bool:
    """Check if the notebooklm CLI tool is installed and accessible.

    Returns:
        True if the `notebooklm` command is found on PATH.
    """
    return shutil.which("notebooklm") is not None


def _run_nlm(
    args: list[str],
    timeout: Optional[int] = 30,
) -> subprocess.CompletedProcess:
    """Run a notebooklm CLI command and return the result.

    Args:
        args: Command arguments (without the "notebooklm" prefix).
        timeout: Maximum seconds to wait (None for no limit).

    Returns:
        CompletedProcess with stdout/stderr captured.

    Raises:
        FileNotFoundError: If notebooklm is not installed.
        subprocess.TimeoutExpired: If the command exceeds timeout.
        subprocess.CalledProcessError: If the command exits non-zero.
    """
    if not check_nlm_installed():
        raise FileNotFoundError(
            "notebooklm CLI not found. Install with: pip install notebooklm-py"
        )

    cmd = ["notebooklm"] + args
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return result


def list_notebooks() -> list[dict]:
    """List all notebooks from the NotebookLM account.

    Calls `notebooklm list --json` and parses the output.

    Returns:
        List of notebook dicts, each containing at minimum an "id"
        and "title" field (exact fields depend on notebooklm-py version).

    Raises:
        RuntimeError: If the command fails or returns invalid JSON.
    """
    result = _run_nlm(["list", "--json"], timeout=60)

    if result.returncode != 0:
        raise RuntimeError(
            f"Failed to list notebooks: {result.stderr.strip()}"
        )

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Invalid JSON from notebooklm list: {e}")

    if isinstance(data, list):
        return data
    if isinstance(data, dict) and 'notebooks' in data:
        return data['notebooks']

    return data if isinstance(data, list) else [data]


def _scan_artifacts(
    notebooks: list[dict],
    artifact_type: str,
) -> list[tuple[str, str, int]]:
    """Scan notebooks for a specific artifact type.

    Sets context for each notebook and checks its artifact list.

    Args:
        notebooks: List of notebook dicts (must have "id" and "title").
        artifact_type: Artifact type to look for ("flashcards" or "quiz").

    Returns:
        List of (notebook_id, title, artifact_count) tuples for notebooks
        that have completed artifacts of the given type.
    """
    results: list[tuple[str, str, int]] = []

    for nb in notebooks:
        nb_id = nb.get('id', '')
        title = nb.get('title', '')

        if not nb_id:
            continue

        # Set notebook context
        ctx = _run_nlm(["use", nb_id], timeout=15)
        if ctx.returncode != 0:
            continue

        # List artifacts
        art_result = _run_nlm(["artifact", "list", "--json"], timeout=15)
        if art_result.returncode != 0:
            continue

        try:
            art_data = json.loads(art_result.stdout)
            artifacts = art_data.get('artifacts', [])
            matching = [
                a for a in artifacts
                if a.get('type_id') == artifact_type
                and a.get('status') == 'completed'
            ]
            if matching:
                results.append((nb_id, title, len(matching)))
        except (json.JSONDecodeError, KeyError, TypeError):
            continue

    return results


def scan_flashcards(
    notebooks: list[dict],
) -> list[tuple[str, str, int]]:
    """Scan notebooks for available flashcard artifacts.

    Args:
        notebooks: List of notebook dicts from list_notebooks().

    Returns:
        List of (notebook_id, title, count) tuples for notebooks with
        completed flashcard artifacts.
    """
    return _scan_artifacts(notebooks, "flashcards")


def scan_quizzes(
    notebooks: list[dict],
) -> list[tuple[str, str, int]]:
    """Scan notebooks for available quiz artifacts.

    Args:
        notebooks: List of notebook dicts from list_notebooks().

    Returns:
        List of (notebook_id, title, count) tuples for notebooks with
        completed quiz artifacts.
    """
    return _scan_artifacts(notebooks, "quiz")


def download_flashcards(
    notebook_id: str,
    output_path: str,
) -> str:
    """Download flashcards from a notebook as JSON.

    Sets the notebook context and downloads the flashcard artifact.

    Args:
        notebook_id: The notebook ID to download from.
        output_path: File path where the JSON will be saved.

    Returns:
        The output_path if successful.

    Raises:
        RuntimeError: If the download fails.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    # Set context
    ctx = _run_nlm(["use", notebook_id], timeout=15)
    if ctx.returncode != 0:
        raise RuntimeError(
            f"Failed to set notebook context: {ctx.stderr.strip()}"
        )

    # Download
    result = _run_nlm(["download", "flashcards", output_path], timeout=60)
    if result.returncode != 0:
        raise RuntimeError(
            f"Failed to download flashcards: {result.stderr.strip()}"
        )

    return output_path


def download_quiz(
    notebook_id: str,
    output_path: str,
) -> str:
    """Download a quiz from a notebook as JSON.

    Sets the notebook context and downloads the quiz artifact.

    Args:
        notebook_id: The notebook ID to download from.
        output_path: File path where the JSON will be saved.

    Returns:
        The output_path if successful.

    Raises:
        RuntimeError: If the download fails.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    # Set context
    ctx = _run_nlm(["use", notebook_id], timeout=15)
    if ctx.returncode != 0:
        raise RuntimeError(
            f"Failed to set notebook context: {ctx.stderr.strip()}"
        )

    # Download
    result = _run_nlm(["download", "quiz", output_path], timeout=60)
    if result.returncode != 0:
        raise RuntimeError(
            f"Failed to download quiz: {result.stderr.strip()}"
        )

    return output_path
