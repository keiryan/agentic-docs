"""Definitions for example and FAQ requirements used throughout the plan."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class ExampleRequirement:
    """Holds per-question requirements for examples and FAQ content."""

    requires_examples: bool = False
    requires_faq: bool = False
    min_examples: int = 0
    clarifications: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "requires_examples": self.requires_examples,
            "requires_faq": self.requires_faq,
            "min_examples": self.min_examples,
            "clarifications": list(self.clarifications),
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "ExampleRequirement":
        return cls(
            requires_examples=payload.get("requires_examples", False),
            requires_faq=payload.get("requires_faq", False),
            min_examples=payload.get("min_examples", 0),
            clarifications=list(payload.get("clarifications", [])),
        )
