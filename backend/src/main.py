"""
FastAPI Application Entrypoint.

Serves the compiled React frontend as static files and mounts
all API routes under the /api/v1/ prefix.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from src.api.router import api_router

app = FastAPI(
    title="Automated CV Tailor & ATS Generator",
    description="AI-powered SaaS to tailor CVs and generate ATS-compliant PDFs.",
    version="1.0.0",
)

# --- API Routes ---
app.include_router(api_router, prefix="/api/v1")

# --- Serve React SPA Static Files ---
# This block serves the compiled Vite frontend from the /app/frontend/dist directory.
# It must come AFTER the API router so API routes take precedence.
FRONTEND_DIST = Path(__file__).parent.parent / "frontend" / "dist"

if FRONTEND_DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str) -> FileResponse:
        """Catch-all route to serve the React SPA for client-side routing."""
        return FileResponse(
            FRONTEND_DIST / "index.html",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate"}
        )
