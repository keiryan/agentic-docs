# Agentic Docs — Node Edition

This repository hosts a Node.js + Next.js implementation of the Agentic Docs workflow dashboard. It exposes a fast, Vercel-friendly front end alongside reusable libraries for orchestrating documentation agents in JavaScript.

## What's inside

- **Next.js 14 application** with an immersive dashboard that visualizes question status, QA feedback, and the reconciliation timeline.
- **TypeScript agent utilities** that score drafts for subjective language, ensure FAQ/example coverage, and produce aggregated summaries.
- **CLI reporter** (`npm run status`) for terminal-friendly progress checks sharing the same data model as the UI.
- **File-based data store** under `data/` to keep project plans and review trails portable between local and hosted environments.

## Getting started

1. Install dependencies:

   ```bash
   npm install
   ```

2. Run the development server:

   ```bash
   npm run dev
   ```

   Open http://localhost:3000 to explore the dashboard.

3. Inspect progress from the CLI:

   ```bash
   npm run status
   ```

## Deployment

The project is ready for Vercel out of the box—just import the repository and deploy. All logic executes in Node, and the filesystem-based data store is compatible with Vercel's build/edge runtimes (for dynamic data you can swap in a database or KV store).

## Data contracts

Data lives in two JSON files to keep environments in sync:

- `data/project-plan.json` — current project plan with per-question requirements, drafts, and review metadata.
- `data/review/timeline.json` — chronological decision trail emitted by the reconciliation loop.

The server, API route, and CLI load these files via shared utilities, ensuring that UI and automation stay consistent.
