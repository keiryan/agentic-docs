"""Vercel entrypoint that exposes the FastAPI app."""

from src.web import app

handler = app
