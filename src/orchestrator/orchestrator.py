"""Coordinates the writing and QA agents with a reconciliation loop."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List

from agents.base import ReviewResult, ReviewStatus
from agents.qa_review import ExampleFAQAgent
from agents.writing import FAQWritingAgent, WritingContext

from .plan import FAQQuestionPlan, ProjectPlan, QuestionStatus


@dataclass
class OrchestratorConfig:
    """Runtime configuration for the orchestrator."""

    max_revisions: int = 3
    review_directory: Path = Path("data/review")
    state_file: Path = Path("data/orchestrator_state.json")


class DocumentationOrchestrator:
    """Runs the documentation workflow end-to-end."""

    def __init__(
        self,
        plan: ProjectPlan,
        writing_agent: FAQWritingAgent,
        qa_agent: ExampleFAQAgent,
        config: OrchestratorConfig | None = None,
    ) -> None:
        self.plan = plan
        self.writing_agent = writing_agent
        self.qa_agent = qa_agent
        self.config = config or OrchestratorConfig()

    def run(self) -> None:
        """Execute the workflow for each question in the plan."""

        for question in self.plan:
            if question.status == QuestionStatus.APPROVED:
                continue
            self._process_question(question)
        self.save_state()

    def _process_question(self, question_plan: FAQQuestionPlan) -> None:
        """Iteratively draft and review content until approved or limit reached."""

        prior_feedback = self._collect_feedback_messages(question_plan)

        for attempt in range(1, self.config.max_revisions + 1):
            question_plan.status = QuestionStatus.IN_PROGRESS
            context = WritingContext(
                question_id=question_plan.identifier,
                question=question_plan.question,
                guidelines=question_plan.guidelines,
                requirements=question_plan.requirements,
                prior_feedback=prior_feedback,
            )
            response = self.writing_agent.generate_answer(context)
            question_plan.add_draft(response.content)

            review = self.qa_agent.review(
                question_id=question_plan.identifier,
                question=question_plan.question,
                answer=response.content,
                guidelines=question_plan.guidelines,
                requirements=question_plan.requirements,
            )
            question_plan.add_feedback("QA Agent", review)

            self._persist_decision(
                question_plan=question_plan,
                attempt=attempt,
                draft=response.content,
                review=review,
            )

            if review.status == ReviewStatus.APPROVED:
                break

            prior_feedback = [issue.message for issue in review.issues]
        else:
            question_plan.status = QuestionStatus.IN_PROGRESS

    def _collect_feedback_messages(self, question_plan: FAQQuestionPlan) -> List[str]:
        messages: List[str] = []
        for feedback in question_plan.feedback:
            messages.extend(feedback.result.comments)
            for issue in feedback.result.issues:
                messages.append(issue.message)
        return messages

    def _persist_decision(
        self,
        question_plan: FAQQuestionPlan,
        attempt: int,
        draft: str,
        review: ReviewResult,
    ) -> None:
        payload = {
            "question_id": question_plan.identifier,
            "attempt": attempt,
            "draft": draft,
            "review": {
                "status": review.status.value,
                "comments": review.comments,
                "issues": [
                    {
                        "message": issue.message,
                        "guidance": issue.guidance,
                        "location": issue.location,
                    }
                    for issue in review.issues
                ],
            },
        }
        review_path = (
            self.config.review_directory
            / f"{question_plan.identifier}_attempt{attempt}.json"
        )
        review_path.parent.mkdir(parents=True, exist_ok=True)
        review_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        qa_summary_path = review_path.with_suffix(".qa.json")
        self.qa_agent.persist_review(qa_summary_path, review)

    def save_state(self) -> None:
        payload = {
            "plan": self.plan.to_dict(),
            "progress": {
                "completion_percentage": self.plan.completion_percentage(),
                "outstanding_clarifications": self.plan.outstanding_items(),
            },
        }
        self.config.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.config.state_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load_state(self) -> None:
        if not self.config.state_file.exists():
            return
        payload = json.loads(self.config.state_file.read_text(encoding="utf-8"))
        self.plan = ProjectPlan.from_dict(payload["plan"])
