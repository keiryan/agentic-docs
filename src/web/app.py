"""FastAPI app that exposes orchestrator progress via HTML and JSON."""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from state import StateNotFoundError, load_state, summarize_progress

app = FastAPI(title="Agentic Docs Dashboard")

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.get("/api/status")
def api_status() -> dict:
    """Return the orchestrator state for API clients."""

    try:
        state = load_state()
    except StateNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return summarize_progress(state)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    """Render the dashboard summarizing orchestrator progress."""

    try:
        summary = summarize_progress(load_state())
    except StateNotFoundError:
        summary = {
            "project_title": "No orchestrator state",
            "completion_percentage": 0,
            "questions": [],
            "outstanding": {},
            "raw": {},
            "missing_state": True,
        }
    else:
        summary["missing_state"] = False

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "summary": summary,
        },
    )
