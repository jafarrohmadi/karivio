# ==============================================================================
# Karivio AI SaaS - Production Dockerfile
# Lightweight Python 3.11 container with PostgreSQL client & healthchecks
# ==============================================================================

FROM python:3.11-slim AS runner

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    APP_HOME=/app

WORKDIR $APP_HOME

# Install system dependencies (curl for healthcheck, libpq for PostgreSQL)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq-dev \
    gcc \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
# requirements.lock pins every package to the versions CI tested (regenerate it when requirements.txt changes)
COPY requirements.txt requirements.lock ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.lock
# The ATS CV PDF and the CV-import PDF are rendered with Playwright Chromium; without the browser every
# export returns 503.
RUN python -m playwright install --with-deps chromium

# Copy application source code
COPY . .

# Create upload and generation directories with proper permissions
RUN mkdir -p uploads generated_forms && \
    chmod +x docker-entrypoint.sh

# Expose Karivio web service port
EXPOSE 8000

# Health check endpoint (public liveness probe)
HEALTHCHECK --interval=10s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/healthz || exit 1

ENTRYPOINT ["./docker-entrypoint.sh"]
