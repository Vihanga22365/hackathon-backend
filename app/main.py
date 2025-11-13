"""
FastAPI entrypoint for the Hackathon Travel API.

Responsibilities:
- Load environment (dotenv)
- Initialize FastAPI app
- Register API routes from app.routes
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI

# Load environment variables from .env (if present)
load_dotenv()

# Local imports (project modules)
from .routes import router

# ------------------------------------------------------------------------------
# Configuration
# ------------------------------------------------------------------------------

APP_NAME = "Hackathon Travel API"
APP_VERSION = "0.1.0"
DB_TYPE = os.getenv("FIREBASE_DB_TYPE", "firestore").lower()

# ------------------------------------------------------------------------------
# App Initialization
# ------------------------------------------------------------------------------

app = FastAPI(title=APP_NAME, version=APP_VERSION)

# Optional: Startup/Shutdown hooks
# @app.on_event("startup")
# async def on_startup():
#     # Add lazy init, warmups, etc.
#     pass
#
# @app.on_event("shutdown")
# async def on_shutdown():
#     # Cleanup, flush logs, etc.
#     pass

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# Routers
# ------------------------------------------------------------------------------

app.include_router(router)

# ------------------------------------------------------------------------------
# Optional: Local run entrypoint
# ------------------------------------------------------------------------------

if __name__ == "__main__":
    # Useful for local dev runs: python -m app.main
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
