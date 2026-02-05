# RodSafe Backend Dockerfile (UV + CPU-optimized)
# ~3-4GB image instead of 20GB, 10x faster installs with UV
# ============================================================================
# Build args:
#   --build-arg GPU=true  -> Use GPU/CUDA dependencies (larger)
#   Default: CPU-only (much smaller and faster to build)
# ============================================================================

# =============================================================================
# Stage 1: Builder with UV
# =============================================================================
FROM python:3.10-slim AS builder

ARG GPU=false

LABEL maintainer="RodSafe Team"
LABEL version="1.0.0"
LABEL description="RodSafe Backend - Bike Safety Rod Detection API"

WORKDIR /build

# Install build dependencies and UV
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install UV - much faster than pip (Rust-based package manager)
ENV UV_INSTALL_DIR="/usr/local/bin"
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment with UV
RUN /usr/local/bin/uv venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
ENV VIRTUAL_ENV="/opt/venv"

# UV settings for slow connections
ENV UV_HTTP_TIMEOUT=300
ENV UV_REQUEST_TIMEOUT=300

# Copy requirements files
COPY requirements-cpu.txt requirements-gpu.txt ./

# Install Python dependencies with UV (10x faster than pip)
# Use CPU or GPU requirements based on build arg
# --compile-bytecode for faster startup, retries for flaky connections
RUN if [ "$GPU" = "true" ]; then \
        /usr/local/bin/uv pip install --no-cache --compile-bytecode -r requirements-gpu.txt; \
    else \
        /usr/local/bin/uv pip install --no-cache --compile-bytecode -r requirements-cpu.txt; \
    fi

# =============================================================================
# Stage 2: Production
# =============================================================================
FROM python:3.10-slim AS production

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Install runtime dependencies (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Create non-root user for security
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

# Copy application code
COPY --chown=appuser:appgroup ./app /app/app

# Create directories for models, ml-assets mount, and temp files
RUN mkdir -p /app/models /app/ml-assets /app/temp && \
    chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/v1/health')" || exit 1

# Default command
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# =============================================================================
# Stage 3: Development (optional)
# =============================================================================
FROM production AS development

USER root

# Install UV in production image for dev dependencies
RUN apt-get update && apt-get install -y --no-install-recommends curl && \
    curl -LsSf https://astral.sh/uv/install.sh | sh && \
    rm -rf /var/lib/apt/lists/*

# Install development dependencies with UV
RUN /usr/local/bin/uv pip install --no-cache \
    pytest \
    pytest-asyncio \
    httpx \
    ruff \
    black

USER appuser

# Development command with reload
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
