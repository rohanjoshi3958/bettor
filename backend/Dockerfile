# Build with context `backend/` only — no bundled UI. For deploy, use repo-root `Dockerfile`.
# Optional: AWS App Runner, ECS, or local `docker run -p 8000:8000`
FROM python:3.11-slim@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
# Render/Fly/etc. set PORT; default 8000 for local `docker run -p 8000:8000`
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
