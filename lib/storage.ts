import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { DashboardState, ProjectPlan, TimelineEntry } from './types';
import { computeSummary } from './summary';
import { evaluateQuestions } from './agents/qa';

const DATA_DIR = path.join(process.cwd(), 'data');
const PLAN_PATH = path.join(DATA_DIR, 'project-plan.json');
const TIMELINE_PATH = path.join(DATA_DIR, 'review', 'timeline.json');

async function loadJsonFile<T>(filePath: string, fallback: T): Promise<T> {
  try {
    const raw = await readFile(filePath, 'utf8');
    return JSON.parse(raw) as T;
  } catch (error) {
    return fallback;
  }
}

export async function loadPlan(): Promise<ProjectPlan> {
  return loadJsonFile<ProjectPlan>(PLAN_PATH, {
    projectName: 'Agentic Docs',
    updatedAt: new Date().toISOString(),
    questions: []
  });
}

export async function loadTimeline(): Promise<TimelineEntry[]> {
  return loadJsonFile<TimelineEntry[]>(TIMELINE_PATH, []);
}

export async function loadDashboardState(): Promise<DashboardState> {
  const plan = await loadPlan();
  const timeline = await loadTimeline();
  const evaluatedPlan = evaluateQuestions(plan);
  const summary = computeSummary(evaluatedPlan);
  return { plan: evaluatedPlan, summary, timeline };
}
