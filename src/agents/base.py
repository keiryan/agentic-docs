"""Common agent dataclasses and enums for the agentic docs workflow."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class ReviewStatus(str, Enum):
    """Represents the possible outcomes of an automated review."""

    APPROVED = "approved"
    NEEDS_REVISION = "needs_revision"
    BLOCKED = "blocked"


@dataclass
class ReviewIssue:
    """Represents a single quality issue discovered during QA."""

    message: str
    guidance: Optional[str] = None
    location: Optional[str] = None


@dataclass
class ReviewResult:
    """Container for review outcomes shared with the orchestrator."""

    status: ReviewStatus
    comments: List[str] = field(default_factory=list)
    issues: List[ReviewIssue] = field(default_factory=list)


@dataclass
class AgentResponse:
    """Structured response from a generative agent."""

    question_id: str
    content: str
    metadata: dict = field(default_factory=dict)
