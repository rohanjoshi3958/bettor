"""First-party, cookie-free page-load counts; no persistent visitor identifier."""
from __future__ import annotations

import ipaddress
import logging
import os
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Request, Response

from app.logging_config import log_event, request_id_var

router = APIRouter(prefix="/api/analytics", tags=["analytics"])
logger = logging.getLogger("bettor.analytics")
ORIGINS = {"https://bettor.studio", "https://www.bettor.studio"}
PAGES = Literal["picks", "leagues", "privacy"]


@lru_cache(maxsize=1)
def _geo_reader():
    """Open the local, memory-mapped DB-IP Lite database once per process."""
    try:
        import maxminddb

        reader = maxminddb.open_database(
            os.getenv("GEOIP_DATABASE", "/opt/bettor/geoip.mmdb")
        )
        log_event(logger, logging.INFO, "analytics_geoip_ready")
        return reader
    except (ImportError, OSError, ValueError):
        # Analytics must never take down the odds service.
        log_event(logger, logging.WARNING, "analytics_geoip_unavailable")
        return None


def _client_ip(request: Request) -> str | None:
    # Render forwards X-Forwarded-For. Use the nearest public address in the
    # forwarded chain (not a caller-supplied leftmost prefix). Location is
    # approximate and this header must not be used for authorization.
    candidates = request.headers.get("x-forwarded-for", "").split(",")
    for candidate in reversed(candidates):
        try:
            address = ipaddress.ip_address(candidate.strip())
        except ValueError:
            continue
        if address.is_global:
            return str(address)
    return None


def _location(ip: str | None) -> dict[str, str]:
    unknown = {"country": "Unknown", "region": "Unknown", "city": "Unknown"}
    if not ip:
        return unknown
    reader = _geo_reader()
    if reader is None:
        return unknown
    try:
        data = reader.get(ip) or {}
        subdivisions = data.get("subdivisions") or [{}]
        return {
            "country": data.get("country", {}).get("iso_code") or "Unknown",
            "region": subdivisions[0].get("names", {}).get("en") or "Unknown",
            "city": data.get("city", {}).get("names", {}).get("en") or "Unknown",
        }
    except (ValueError, OSError, KeyError, TypeError, AttributeError, IndexError):
        return unknown


@router.post("/pageview", status_code=204)
def pageview(request: Request, page: PAGES) -> Response:
    headers = request.headers
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    # Same-origin browser pages only. No page URL, query string, referrer,
    # cookies, device details or identifier is accepted as analytics data.
    if (
        headers.get("origin") not in ORIGINS
        or headers.get("sec-fetch-site") not in (None, "same-origin")
        or headers.get("dnt") == "1"
        or headers.get("sec-gpc") == "1"
    ):
        return response
    # Suppress request-id correlation on this dedicated analytics record.
    token = request_id_var.set(None)
    try:
        location = _location(_client_ip(request))
        log_event(logger, logging.INFO, "analytics_pageview", page=page, **location)
    finally:
        request_id_var.reset(token)
    return response
