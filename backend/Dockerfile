FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ✅ Copy all backend code (main.py + app/)
COPY . /app

# ✅ Allow imports like `from app.routers import ...`
ENV PYTHONPATH=/app
# Ensure Python output is unbuffered for Docker logging
ENV PYTHONUNBUFFERED=1
# ✅ Uvicorn will find main.py here
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"]
