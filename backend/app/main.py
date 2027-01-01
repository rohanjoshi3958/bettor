"""FastAPI application assembly."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import Response
from starlette.types import Scope

from app.api.analytics import router as analytics_router
from app.api.metrics import router as metrics_router
from app.api.pages import router as pages_router
from app.api.picks import router as picks_router
from app.config import STATIC, get_cors_origins, load_environment
from app.logging_config import configure_logging, get_log_format, get_logger, log_event
from app.middleware import RequestLoggingMiddleware

load_environment()
configure_logging()

app = FastAPI(title="Bettor", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    # Origins are read from CORS_ALLOWED_ORIGINS (comma-separated) at startup.
    # See app/config.py — get_cors_origins() — for full documentation.
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)
# Outermost for requests: added last so it wraps CORS and sees the final status.
app.add_middleware(RequestLoggingMiddleware)

app.include_router(picks_router)
app.include_router(metrics_router)
app.include_router(analytics_router)
app.include_router(pages_router)


class RevalidatedStaticFiles(StaticFiles):
    """Ask browsers to revalidate JS/CSS so deploys are not stuck on a cached module."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response(path, scope)
        if path.endswith((".js", ".css")):
            response.headers["Cache-Control"] = "no-cache"
        return response


app.mount(
    "/assets",
    RevalidatedStaticFiles(directory=str(STATIC / "assets")),
    name="assets",
)

log_event(
    get_logger("bettor"),
    logging.INFO,
    "application_started",
    log_format=get_log_format(),
)
