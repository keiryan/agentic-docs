import { ProjectPlan, ReviewStatus, StatusSummary } from './types';

const STATUS_ORDER: ReviewStatus[] = ['not_started', 'in_progress', 'needs_revision', 'approved'];

export function computeSummary(plan: ProjectPlan): StatusSummary {
  const totals: Record<ReviewStatus, number> = {
    not_started: 0,
    in_progress: 0,
    needs_revision: 0,
    approved: 0
  };

  let outstandingClarifications = 0;
  let flaggedItems = 0;

  for (const question of plan.questions) {
    const status = question.review?.status ?? 'not_started';
    totals[status] += 1;
    if (question.clarification) {
      outstandingClarifications += 1;
    }
    if (question.draft?.subjectiveFlags?.length) {
      flaggedItems += question.draft.subjectiveFlags.length;
    }
  }

  const overall = plan.questions.length;
  const completed = totals.approved;
  const completionPercent = overall === 0 ? 0 : Math.round((completed / overall) * 100);

  return {
    totals: { ...totals, overall },
    completionPercent,
    outstandingClarifications,
    flaggedItems
  };
}

export function sortStatus(a: ReviewStatus, b: ReviewStatus): number {
  return STATUS_ORDER.indexOf(a) - STATUS_ORDER.indexOf(b);
}
