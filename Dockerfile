# Build from repo root so hosts that only look for ./Dockerfile work without extra settings.
FROM python:3.11-slim@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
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
