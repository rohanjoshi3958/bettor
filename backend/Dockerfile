# Build with context `backend/` only — no bundled UI. For deploy, use repo-root `Dockerfile`.
# Optional: AWS App Runner, ECS, or local `docker run -p 8000:8000`
FROM ghcr.io/astral-sh/uv:0.12.3@sha256:2d890623d310b57771ce840f0da5eed5fc6d657da05ffaa45d82797b53fa3abc AS uv
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY pyproject.toml uv.lock ./
RUN --mount=from=uv,source=/uv,target=/bin/uv \
    uv sync --locked --no-dev --no-build --no-cache
ENV PATH="/app/.venv/bin:$PATH"
# Starlette validates the assets mount at startup even in the API-only image.
RUN mkdir -p frontend/assets
COPY . .
EXPOSE 8000
# Render/Fly/etc. set PORT; default 8000 for local `docker run -p 8000:8000`
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
