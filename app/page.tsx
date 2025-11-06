import { loadDashboardState } from '@/lib/storage';
import { sortStatus } from '@/lib/summary';
import { formatDate, titleCase } from '@/lib/utils';
import { QuestionPlan } from '@/lib/types';
import StatusBadge from './status-badge';

function RequirementList({ question }: { question: QuestionPlan }) {
  const { requiresExample, requiresFaq } = question.requirement;
  return (
    <ul className="requirements">
      <li className="requirement-item">
        <span>Example</span>
        {requiresExample ? (
          <StatusBadge
            status={question.draft?.examples.length ? 'approved' : 'needs_revision'}
            label={question.draft?.examples.length ? 'Provided' : 'Missing'}
          />
        ) : (
          <StatusBadge status="approved" label="Not required" />
        )}
      </li>
      <li className="requirement-item">
        <span>FAQ</span>
        {requiresFaq ? (
          <StatusBadge
            status={question.draft?.faqs.length ? 'approved' : 'needs_revision'}
            label={question.draft?.faqs.length ? 'Provided' : 'Missing'}
          />
        ) : (
          <StatusBadge status="approved" label="Not required" />
        )}
      </li>
    </ul>
  );
}

export default async function DashboardPage() {
  const { plan, summary, timeline } = await loadDashboardState();
  const questions = [...plan.questions].sort((a, b) => sortStatus(a.review?.status ?? 'not_started', b.review?.status ?? 'not_started'));

  return (
    <section>
      <header>
        <h1>{plan.projectName}</h1>
        <p>End-to-end observability for your agentic documentation workflow.</p>
        <small>Last updated {formatDate(plan.updatedAt)}</small>
      </header>

      <div className="grid two" style={{ marginTop: '32px' }}>
        <div className="card">
          <h3>Progress</h3>
          <p style={{ fontSize: '2.5rem', fontWeight: 700 }}>{summary.completionPercent}%</p>
          <p>
            {summary.totals.approved} / {summary.totals.overall} questions approved
          </p>
        </div>
        <div className="card">
          <h3>Quality Gates</h3>
          <p>{summary.flaggedItems} subjective language flags</p>
          <p>{summary.outstandingClarifications} clarifications outstanding</p>
        </div>
      </div>

      <h2 style={{ marginTop: '40px' }}>Question Breakdown</h2>
      <table className="table">
        <thead>
          <tr>
            <th>Question</th>
            <th>Owner</th>
            <th>Status</th>
            <th>Flags</th>
          </tr>
        </thead>
        <tbody>
          {questions.map((question) => (
            <tr key={question.id}>
              <td>
                <strong>{question.prompt}</strong>
              </td>
              <td>{question.owner}</td>
              <td>
                <StatusBadge status={question.review?.status ?? 'not_started'} />
              </td>
              <td>
                {question.draft?.subjectiveFlags?.length ? (
                  <span>{question.draft.subjectiveFlags.join(', ')}</span>
                ) : (
                  <span style={{ color: 'rgba(148, 163, 184, 0.7)' }}>None</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="grid two" style={{ marginTop: '48px' }}>
        {questions.map((question) => (
          <div className="card" key={`${question.id}-detail`}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
              <h3>{question.prompt}</h3>
              <StatusBadge status={question.review?.status ?? 'not_started'} />
            </div>
            <p>
              <strong>Reviewer:</strong> {question.review?.reviewer ?? 'Awaiting assignment'}
            </p>
            <RequirementList question={question} />
            {question.clarification && (
              <p>
                <strong>Clarification:</strong> {question.clarification}
              </p>
            )}
            {question.review && (
              <p>
                <strong>Feedback:</strong> {question.review.comments}
              </p>
            )}
          </div>
        ))}
      </div>

      <h2 style={{ marginTop: '48px' }}>Decision Trail</h2>
      <div className="timeline">
        {timeline.length === 0 && <p>No review activity recorded yet.</p>}
        {timeline.map((entry) => (
          <div className="timeline-entry" key={entry.id}>
            <strong>{titleCase(entry.status)}</strong>
            <p>{entry.message}</p>
            <small>
              {formatDate(entry.timestamp)} — {entry.actor} (Question {entry.questionId})
            </small>
          </div>
        ))}
      </div>

      <footer style={{ marginTop: '64px' }}>
        Deployed as a Next.js application — optimized for Vercel &amp; local Node workflows.
      </footer>
    </section>
  );
}
