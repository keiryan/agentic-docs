"""Automated QA agent for verifying FAQ content against project guidelines."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Sequence

from .base import ReviewIssue, ReviewResult, ReviewStatus
from .requirements import ExampleRequirement


@dataclass
class SubjectiveLanguageRule:
    """Represents a simple heuristic for identifying subjective language."""

    term: str
    explanation: str

    def matches(self, text: str) -> bool:
        pattern = re.compile(rf"\b{re.escape(self.term)}\b", re.IGNORECASE)
        return bool(pattern.search(text))


@dataclass
class ExampleFAQAgent:
    """Reviews generated FAQ content and flags rule violations."""

    subjective_rules: Sequence[SubjectiveLanguageRule] = field(
        default_factory=lambda: (
            SubjectiveLanguageRule(
                term="amazing",
                explanation="Prefer concrete descriptions over subjective praise.",
            ),
            SubjectiveLanguageRule(
                term="awesome",
                explanation="Tone guidelines discourage hype-filled adjectives.",
            ),
            SubjectiveLanguageRule(
                term="fantastic",
                explanation="Stick to factual assessments in documentation.",
            ),
            SubjectiveLanguageRule(
                term="incredible",
                explanation="Use measurable outcomes instead of subjective language.",
            ),
        )
    )

    def review(
        self,
        question_id: str,
        question: str,
        answer: str,
        guidelines: Iterable[str],
        requirements: ExampleRequirement,
    ) -> ReviewResult:
        """Validate the generated answer against quality rules."""

        issues: List[ReviewIssue] = []
        comments: List[str] = []

        issues.extend(self._check_subjective_language(answer))
        issues.extend(self._check_example_requirements(answer, requirements))
        faq_issue = self._check_faq_requirement(answer, requirements)
        if faq_issue:
            issues.append(faq_issue)

        if issues:
            comments.append(
                "Revisions required before the FAQ entry can be published."
            )
            status = ReviewStatus.NEEDS_REVISION
        else:
            comments.append("All automated QA checks passed.")
            status = ReviewStatus.APPROVED

        comments.extend(self._guideline_summaries(guidelines))
        return ReviewResult(status=status, comments=comments, issues=issues)

    def _check_subjective_language(self, text: str) -> List[ReviewIssue]:
        matches = []
        for rule in self.subjective_rules:
            if rule.matches(text):
                matches.append(
                    ReviewIssue(
                        message=f"Subjective language detected: '{rule.term}'.",
                        guidance=rule.explanation,
                    )
                )
        return matches

    def _check_example_requirements(
        self, answer: str, requirements: ExampleRequirement
    ) -> List[ReviewIssue]:
        if not requirements.requires_examples:
            return []

        example_mentions = len(re.findall(r"example", answer, re.IGNORECASE))
        if example_mentions >= requirements.min_examples:
            return []

        return [
            ReviewIssue(
                message=(
                    "Insufficient examples provided. "
                    f"Expected at least {requirements.min_examples}, "
                    f"found {example_mentions}."
                ),
                guidance="Add concrete, scenario-driven examples to illustrate usage.",
            )
        ]

    def _check_faq_requirement(
        self, answer: str, requirements: ExampleRequirement
    ) -> ReviewIssue | None:
        if not requirements.requires_faq:
            return None

        if re.search(r"\bfaq\b", answer, re.IGNORECASE):
            return None

        return ReviewIssue(
            message="FAQ section missing despite being required.",
            guidance="Add a clearly labeled FAQ heading and supporting questions.",
        )

    def _guideline_summaries(self, guidelines: Iterable[str]) -> List[str]:
        return [f"Guideline referenced: {item}" for item in guidelines]

    def persist_review(self, path: Path, result: ReviewResult) -> None:
        """Persist the review output as JSON for later analysis."""

        payload = {
            "status": result.status.value,
            "comments": result.comments,
            "issues": [
                {
                    "message": issue.message,
                    "guidance": issue.guidance,
                    "location": issue.location,
                }
                for issue in result.issues
            ],
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
