import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.database import engine, Base
from app.models import NPUser, Baby, Appointment  # noqa: F401 — import to register models
from app.routers import auth, babies, appointments, parent, schedule

# Create all tables on startup (simple, no Alembic needed for SQLite dev)
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Wide open for demo/local use
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(babies.router)
app.include_router(appointments.router)
app.include_router(parent.router)
app.include_router(schedule.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name}


# Serve frontend static files (built with `npm run build`)
# This allows the entire app to run on a single port — great for ngrok demos.
FRONTEND_DIST = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
FRONTEND_DIST = os.path.abspath(FRONTEND_DIST)

if os.path.isdir(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        """Catch-all: serve index.html for all non-API routes (SPA routing)."""
        index = os.path.join(FRONTEND_DIST, "index.html")
        return FileResponse(index)
