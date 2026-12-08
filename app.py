from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import FileResponse

from backend.app.main import app

FRONTEND_DIST = Path(__file__).resolve().parent / "frontend" / "dist"

if FRONTEND_DIST.is_dir():
    @app.get("/{path:path}", include_in_schema=False)
    def serve_frontend(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")

        requested = (FRONTEND_DIST / path).resolve()
        if not requested.is_relative_to(FRONTEND_DIST.resolve()):
            raise HTTPException(status_code=404, detail="Not found")
        if requested.is_file():
            return FileResponse(requested)
        return FileResponse(FRONTEND_DIST / "index.html")
