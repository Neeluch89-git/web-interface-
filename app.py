"""
Top-level app entrypoint that re-exports the FastAPI `app` defined
in `backend/app.py` so commands like `uvicorn app:app` work from the
project root.
"""
from backend.app import app  # re-export FastAPI instance
