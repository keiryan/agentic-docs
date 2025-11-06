import { loadDashboardState } from '@/lib/storage';
import { formatDate, titleCase } from '@/lib/utils';

async function run() {
  const { plan, summary } = await loadDashboardState();

  console.log(`\n${plan.projectName} — Status Report`);
  console.log(`Updated: ${formatDate(plan.updatedAt)}`);
  console.log('\nTotals:');
  for (const [status, count] of Object.entries(summary.totals)) {
    if (status === 'overall') continue;
    console.log(`  ${titleCase(status)}: ${count}`);
  }
  console.log(`  Overall: ${summary.totals.overall}`);

  console.log('\nQuestions:');
  for (const question of plan.questions) {
    const status = question.review?.status ?? 'not_started';
    const flags = question.draft?.subjectiveFlags ?? [];
    console.log(`- [${titleCase(status)}] ${question.prompt} (Owner: ${question.owner})`);
    if (flags.length) {
      console.log(`    Flags: ${flags.join(', ')}`);
    }
    if (question.clarification) {
      console.log(`    Clarification: ${question.clarification}`);
    }
  }
}

run();
