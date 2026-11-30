# Production Container for Apex Radar (Remote AI Contract Intelligence)
FROM python:3.11-slim

# Prevent Python from writing pyc files and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Working directory
WORKDIR /app

# Install build dependencies if needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and UI assets
COPY src/ /app/src/
COPY data/ /app/data/

# Default environment configurations (SQLite for local zero-config, override with firestore for GCP)
ENV STORAGE_BACKEND=sqlite
ENV FIRESTORE_DATABASE=apex-radar-db
ENV GCP_PROJECT_ID=vyra-509011

EXPOSE 8080

# Run uvicorn on dynamically bound $PORT
CMD exec uvicorn src.ui.app:app --host 0.0.0.0 --port ${PORT:-8080}
