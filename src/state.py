"""Shared helpers for loading persisted orchestrator state."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

STATE_FILE = Path("data/orchestrator_state.json")


class StateNotFoundError(FileNotFoundError):
    """Raised when the orchestrator state file cannot be found."""


def load_state(path: Path = STATE_FILE) -> Dict[str, Any]:
    """Load orchestrator state data from disk.

    Args:
        path: Optional path override for the state file.

    Returns:
        Parsed JSON payload for the orchestrator state.

    Raises:
        StateNotFoundError: If the state file is missing.
    """

    if not path.exists():
        raise StateNotFoundError(
            "No orchestrator state found. Run the workflow before checking status."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def summarize_progress(state: Dict[str, Any]) -> Dict[str, Any]:
    """Extract a normalized snapshot of workflow progress for UI clients."""

    progress = state.get("progress", {})
    plan = state.get("plan", {})
    questions = plan.get("questions", [])
    activity_feed = []
    for question in questions:
        feedback_entries = question.get("feedback", [])
        if not feedback_entries:
            continue
        activity_feed.append(
            {
                "identifier": question.get("identifier"),
                "status": question.get("status"),
                "feedback": [
                    {
                        "reviewer": entry.get("reviewer", "unknown"),
                        "status": entry.get("status"),
                        "comments": entry.get("comments", []),
                        "issues": entry.get("issues", []),
                    }
                    for entry in feedback_entries
                ],
            }
        )

    return {
        "project_title": plan.get("title", "Untitled Plan"),
        "completion_percentage": progress.get("completion_percentage", 0),
        "questions": [
            {
                "identifier": entry.get("identifier"),
                "question": entry.get("question"),
                "status": entry.get("status"),
                "requirements": entry.get("requirements") or {},
            }
            for entry in questions
        ],
        "outstanding": progress.get("outstanding_clarifications", {}),
        "activity_feed": activity_feed,
        "raw": state,
    }
