"""HTML pages and favicon."""

from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.config import STATIC

router = APIRouter(tags=["pages"])

_HTML_HEADERS = {"Cache-Control": "no-cache"}


@router.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers=_HTML_HEADERS)


@router.get("/supported-leagues")
def supported_leagues():
    return FileResponse(STATIC / "supported-leagues.html", headers=_HTML_HEADERS)


@router.get("/privacy.html")
def privacy():
    return FileResponse(STATIC / "privacy.html", headers=_HTML_HEADERS)


@router.get("/favicon.ico")
def favicon():
    return FileResponse(STATIC / "favicon.svg")


@router.get("/favicon.svg")
def favicon_svg():
    return FileResponse(STATIC / "favicon.svg")
