"""Implements the writing agent responsible for drafting FAQ answers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from .base import AgentResponse


@dataclass
class WritingContext:
    """Context passed to the writing agent for each generation."""

    question_id: str
    question: str
    guidelines: Iterable[str]
    requirements: "ExampleRequirement"
    prior_feedback: List[str]


class FAQWritingAgent:
    """Simple writing agent that produces structured FAQ answers.

    The implementation intentionally keeps the generation deterministic so that
    unit tests can exercise the reconciliation loop without relying on a real
    LLM. A production system could subclass this agent and override
    :meth:`generate_answer`.
    """

    def generate_answer(self, context: WritingContext) -> AgentResponse:
        """Draft a response for the supplied question."""

        bullet_points = [f"- {line}" for line in context.guidelines]
        clarifications = "\n".join(
            f"  * {item}" for item in context.requirements.clarifications
        )
        if clarifications:
            clarifications = f"\nClarifications:\n{clarifications}"

        if context.prior_feedback:
            feedback_note = "\n\nReviewer Feedback Addressed:\n" + "\n".join(
                f"* {item}" for item in context.prior_feedback
            )
        else:
            feedback_note = ""

        content = (
            f"Q: {context.question}\n\n"
            f"Answer must include at least {context.requirements.min_examples} example(s).\n"
            f"Guidelines:\n" + "\n".join(bullet_points)
        )
        if context.requirements.requires_faq:
            content += "\nInclude an FAQ section tailored to follow-up questions."
        if context.requirements.requires_examples:
            content += "\nProvide concrete step-by-step examples."
        content += clarifications + feedback_note

        return AgentResponse(question_id=context.question_id, content=content)


# Import placed at the bottom to avoid circular import during typing
from .requirements import ExampleRequirement  # noqa: E402  pylint: disable=wrong-import-position
