export type ReviewStatus = 'not_started' | 'in_progress' | 'needs_revision' | 'approved';

export interface Requirement {
  id: string;
  label: string;
  requiresExample: boolean;
  requiresFaq: boolean;
  notes?: string;
}

export interface DraftContent {
  body: string;
  examples: string[];
  faqs: string[];
  subjectiveFlags?: string[];
}

export interface ReviewFeedback {
  status: ReviewStatus;
  reviewer: string;
  updatedAt: string;
  comments: string;
}

export interface QuestionPlan {
  id: string;
  prompt: string;
  owner: string;
  requirement: Requirement;
  draft: DraftContent | null;
  review: ReviewFeedback | null;
  clarification?: string | null;
}

export interface ProjectPlan {
  projectName: string;
  updatedAt: string;
  questions: QuestionPlan[];
}

export interface StatusSummary {
  totals: Record<ReviewStatus, number> & { overall: number };
  completionPercent: number;
  outstandingClarifications: number;
  flaggedItems: number;
}

export interface DashboardState {
  plan: ProjectPlan;
  summary: StatusSummary;
  timeline: TimelineEntry[];
}

export interface TimelineEntry {
  id: string;
  questionId: string;
  status: ReviewStatus;
  actor: string;
  message: string;
  timestamp: string;
}
