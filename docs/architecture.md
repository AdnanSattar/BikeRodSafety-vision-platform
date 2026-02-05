# System Architecture

This document provides detailed architecture information for the RodSafe platform. For quick start and usage, see the [root README](../README.md).

## Overview

RodSafe is a containerized ML inference platform for bike safety rod detection. The system is stateless, GPU-optional, and deployable via Docker Compose.

## Container Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Docker Compose Network                       │
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │    nginx     │    │   frontend   │    │   backend    │      │
│  │   (optional) │    │   Next.js    │    │   FastAPI    │      │
│  │   Port 80    │    │   Port 3000  │    │   Port 8000  │      │
│  └──────┬───────┘    └──────────────┘    └──────┬───────┘      │
│         │                                        │              │
│         │  /api/* ─────────────────────────────>│              │
│         │  /* ─────────────────────────────────>│ frontend     │
│         │                                        │              │
│  ───────┴────────────────────────────────────────┴───────────  │
│                        ml-assets (volume, read-only)            │
│                     Models │ Datasets │ Experiments             │
└─────────────────────────────────────────────────────────────────┘
```

## Services

### Backend (FastAPI)

- **Purpose**: YOLOv8 inference and training orchestration
- **Port**: 8000
- **Stateless**: All state in mounted volumes
- **Health Check**: `GET /v1/health`

### Frontend (Next.js)

- **Purpose**: Web UI for inference and monitoring
- **Port**: 3000
- **Build**: Standalone output for minimal image
- **Health Check**: HTTP GET on root

### Nginx (Optional)

- **Purpose**: Reverse proxy for unified access
- **Port**: 80
- **Routes**: `/api/*` → backend, `/*` → frontend

## Data Flow

### Inference Flow

```
User Upload → Frontend → Backend API → Inference Engine → Model Runtime
                                            ↓
                              Result Aggregation → JSON/Image Response
```

### Request Routing (with nginx)

```
Browser Request
     ↓
   nginx:80
     ↓
  ┌─────────────────┐
  │ Route Matching  │
  └────────┬────────┘
           │
    /api/* │ /*
           ↓
  ┌────────┴────────┐
  │                 │
backend:8000   frontend:3000
```

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| FP32 inference | Numerical stability for thin objects |
| Model hot-reload | Update models without container restart |
| ONNX support | Framework-agnostic deployment |
| Stateless API | Horizontal scaling, easy recovery |
| Read-only volumes | Prevent accidental model corruption |
| Non-root containers | Security best practice |

## Volume Mounts

| Mount | Path in Container | Mode | Purpose |
|-------|-------------------|------|---------|
| `./ml-assets` | `/app/ml-assets` | Read-only | Models and datasets |
| Named volume | `/app/temp` | Read-write | Temporary inference files |

## Environment Configuration

Configuration is managed through environment variables:

- **Backend**: Model path, device, thresholds, logging
- **Frontend**: API URL (build-time)
- **Compose**: Port mappings, profiles

See `.env.example` for full configuration options.

## GPU Support

GPU acceleration is optional and enabled via compose override:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up
```

Requirements:
- NVIDIA GPU
- nvidia-container-toolkit
- Docker GPU runtime configured

## Scalability Considerations

- **Horizontal scaling**: Stateless backend allows multiple replicas
- **Load balancing**: nginx can distribute to multiple backends
- **GPU optional**: CPU inference for cost-effective scaling
- **Async processing**: Video inference is non-blocking

## Security

- No PII storage
- No identity inference
- Local-only media processing
- Non-root container execution
- Read-only model volumes
- CORS configuration for API access
