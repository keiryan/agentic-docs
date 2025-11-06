import { ProjectPlan, QuestionPlan } from '../types';

const SUBJECTIVE_TERMS = [
  'simply',
  'obviously',
  'clearly',
  'effortless',
  'game-changing',
  'seamless',
  'beautiful',
  'magical'
];

const SUBJECTIVE_REGEX = new RegExp(`\\b(${SUBJECTIVE_TERMS.join('|')})\\b`, 'gi');

export function evaluateQuestions(plan: ProjectPlan): ProjectPlan {
  const questions = plan.questions.map((question) => ({
    ...question,
    draft: question.draft ? evaluateDraft(question) : null
  }));

  return {
    ...plan,
    questions
  };
}

function evaluateDraft(question: QuestionPlan): QuestionPlan['draft'] {
  if (!question.draft) return null;

  const flags = new Set<string>(question.draft.subjectiveFlags ?? []);
  const matches = question.draft.body.match(SUBJECTIVE_REGEX);

  if (matches) {
    for (const match of matches) {
      flags.add(match.toLowerCase());
    }
  }

  if (question.requirement.requiresExample && question.draft.examples.length === 0) {
    flags.add('missing-example');
  }

  if (question.requirement.requiresFaq && question.draft.faqs.length === 0) {
    flags.add('missing-faq');
  }

  return {
    ...question.draft,
    subjectiveFlags: Array.from(flags)
  };
}
