# agentic-docs

This project orchestrates a documentation workflow with writing and QA review
agents. The orchestrator persists its progress which can be surfaced through a
CLI or a web dashboard.

## Running the workflow dashboard

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Run the orchestrator workflow (not included in this example) so that it
   writes `data/orchestrator_state.json`.

3. Start the FastAPI server locally:

   ```bash
   uvicorn src.web.app:app --reload
   ```

4. Visit `http://127.0.0.1:8000` to view the dashboard. The JSON API is
   available at `/api/status`.

## Deploying to Vercel

The repository includes a `vercel.json` configuration and a Python entrypoint in
`api/index.py`. After pushing the repository, run `vercel deploy` to publish the
dashboard. Vercel will install dependencies from `requirements.txt` and serve
the FastAPI app.
