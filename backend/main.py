"""
Backend entry point - imports the FastAPI app from app.main.

This allows running the server with:
    uvicorn main:app --reload
"""

from app.main import app

__all__ = ["app"]

 
