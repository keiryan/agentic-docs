"""Project planning schema for the documentation orchestrator."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Iterable, List, Sequence

from agents.base import ReviewIssue, ReviewResult, ReviewStatus
from agents.requirements import ExampleRequirement


class QuestionStatus(str, Enum):
    """Represents the lifecycle of a question within the plan."""

    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    APPROVED = "approved"


@dataclass
class ReviewerFeedback:
    """Captures reviewer feedback shared with the orchestrator."""

    reviewer: str
    result: ReviewResult

    def to_dict(self) -> dict:
        return {
            "reviewer": self.reviewer,
            "status": self.result.status.value,
            "comments": list(self.result.comments),
            "issues": [
                {
                    "message": issue.message,
                    "guidance": issue.guidance,
                    "location": issue.location,
                }
                for issue in self.result.issues
            ],
        }


@dataclass
class FAQQuestionPlan:
    """Plan entry describing the content requirements for a single question."""

    identifier: str
    question: str
    guidelines: List[str]
    requirements: ExampleRequirement
    status: QuestionStatus = QuestionStatus.NOT_STARTED
    drafts: List[str] = field(default_factory=list)
    feedback: List[ReviewerFeedback] = field(default_factory=list)

    def add_draft(self, content: str) -> None:
        self.drafts.append(content)
        self.status = QuestionStatus.IN_REVIEW

    def add_feedback(self, reviewer: str, result: ReviewResult) -> None:
        self.feedback.append(ReviewerFeedback(reviewer=reviewer, result=result))
        if result.status == ReviewStatus.APPROVED:
            self.status = QuestionStatus.APPROVED
        else:
            self.status = QuestionStatus.IN_PROGRESS

    def outstanding_clarifications(self) -> Sequence[str]:
        clarifications: List[str] = []
        for item in self.requirements.clarifications:
            clarifications.append(item)
        for review in self.feedback:
            for issue in review.result.issues:
                clarifications.append(issue.message)
        return clarifications

    def to_dict(self) -> dict:
        return {
            "identifier": self.identifier,
            "question": self.question,
            "guidelines": list(self.guidelines),
            "requirements": self.requirements.to_dict(),
            "status": self.status.value,
            "drafts": list(self.drafts),
            "feedback": [entry.to_dict() for entry in self.feedback],
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "FAQQuestionPlan":
        return cls(
            identifier=payload["identifier"],
            question=payload["question"],
            guidelines=list(payload.get("guidelines", [])),
            requirements=ExampleRequirement.from_dict(payload["requirements"]),
            status=QuestionStatus(payload.get("status", QuestionStatus.NOT_STARTED.value)),
            drafts=list(payload.get("drafts", [])),
            feedback=[
                ReviewerFeedback(
                    reviewer=entry.get("reviewer", "unknown"),
                    result=ReviewResult(
                        status=ReviewStatus(entry["status"]),
                        comments=list(entry.get("comments", [])),
                        issues=[
                            ReviewIssue(
                                message=issue.get("message", ""),
                                guidance=issue.get("guidance"),
                                location=issue.get("location"),
                            )
                            for issue in entry.get("issues", [])
                        ],
                    ),
                )
                for entry in payload.get("feedback", [])
            ],
        )


@dataclass
class ProjectPlan:
    """Overall documentation plan shared between agents."""

    title: str
    questions: Dict[str, FAQQuestionPlan] = field(default_factory=dict)

    def register_question(self, plan: FAQQuestionPlan) -> None:
        self.questions[plan.identifier] = plan

    def __iter__(self):
        return iter(self.questions.values())

    def completion_percentage(self) -> float:
        if not self.questions:
            return 0.0
        completed = sum(
            1 for question in self.questions.values()
            if question.status == QuestionStatus.APPROVED
        )
        return round(100 * completed / len(self.questions), 2)

    def outstanding_items(self) -> Dict[str, Sequence[str]]:
        return {
            question.identifier: question.outstanding_clarifications()
            for question in self.questions.values()
            if question.outstanding_clarifications()
        }

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "questions": [item.to_dict() for item in self.questions.values()],
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "ProjectPlan":
        plan = cls(title=payload.get("title", "Untitled Plan"))
        for entry in payload.get("questions", []):
            plan.register_question(FAQQuestionPlan.from_dict(entry))
        return plan

    @classmethod
    def seed(
        cls,
        title: str,
        questions: Iterable[dict],
    ) -> "ProjectPlan":
        plan = cls(title=title)
        for question in questions:
            plan.register_question(
                FAQQuestionPlan(
                    identifier=question["identifier"],
                    question=question["question"],
                    guidelines=list(question.get("guidelines", [])),
                    requirements=ExampleRequirement.from_dict(
                        question.get("requirements", {})
                    ),
                )
            )
        return plan
