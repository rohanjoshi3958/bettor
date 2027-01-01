# Build from repo root so hosts that only look for ./Dockerfile work without extra settings.
FROM ghcr.io/astral-sh/uv:0.12.3@sha256:2d890623d310b57771ce840f0da5eed5fc6d657da05ffaa45d82797b53fa3abc AS uv
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY backend/pyproject.toml backend/uv.lock ./
RUN --mount=from=uv,source=/uv,target=/bin/uv \
    uv sync --locked --no-dev --no-build --no-cache
ENV PATH="/app/.venv/bin:$PATH"
ENV GEOIP_DATABASE=/opt/bettor/geoip.mmdb
COPY backend/scripts/download_geoip.py /tmp/download_geoip.py
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && python /tmp/download_geoip.py \
    && rm /tmp/download_geoip.py \
    && rm -rf /var/lib/apt/lists/*
COPY backend/ .
COPY frontend ./frontend
EXPOSE 8000
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
