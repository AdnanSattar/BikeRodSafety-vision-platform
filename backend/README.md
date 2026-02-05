# RodSafe Backend

FastAPI backend for YOLOv8 inference. See the [root README](../README.md) for full project documentation.

## Features

- Image and video inference with YOLOv8
- NDJSON streaming for real-time video detection
- PyTorch (.pt) and ONNX (.onnx) model support
- FP32 precision mode for numerical stability
- Model hot-reload without container restart

## Quick Start

**Recommended:** Use Docker Compose from the project root (see [root README](../README.md)).

### Local Development

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Access Points

| URL | Description |
|-----|-------------|
| http://localhost:8000/docs | Swagger UI |
| http://localhost:8000/redoc | ReDoc |
| http://localhost:8000/v1/health | Health check |

## API Endpoints

### Health & Status

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/health` | GET | Basic health check |
| `/v1/ready` | GET | Readiness check with model status |
| `/v1/info` | GET | System configuration |

### Inference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/inference/image` | POST | Detect objects in image |
| `/v1/inference/image/annotated` | POST | Get annotated image |
| `/v1/inference/video` | POST | Detect objects in video |
| `/v1/inference/video/stream` | POST | Stream video detections (NDJSON) |
| `/v1/inference/reload` | POST | Reload model |

### Training (Stub)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/training/command` | POST | Generate CLI training command |
| `/v1/training/jobs` | GET | List training jobs |
| `/v1/training/datasets` | GET | List available datasets |

**Note:** Training endpoints are stub implementations. They generate CLI commands but do not execute training.

## Docker

**Recommended:** Use Docker Compose from the project root:

```bash
docker compose up backend --build
```

### Standalone Docker

```bash
# Build image
docker build -t rodsafe-backend:latest .

# Run with model volume
docker run -p 8000:8000 \
  -v $(pwd)/../ml-assets:/app/ml-assets:ro \
  -e MODEL_PATH=/app/ml-assets/models/best.pt \
  rodsafe-backend:latest
```

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── health.py      # Health endpoints
│   │       ├── inference.py   # Inference endpoints
│   │       └── training.py    # Training endpoints
│   ├── core/
│   │   ├── config.py          # Settings
│   │   ├── device.py          # CPU/GPU detection
│   │   └── logging.py         # Structured logging
│   ├── ml/
│   │   ├── model_loader.py    # PT/ONNX loading
│   │   ├── inference_engine.py# Detection pipeline
│   │   └── training_engine.py # Training (stub)
│   ├── schemas/
│   │   ├── inference.py       # Request/response models
│   │   └── training.py        # Training schemas
│   ├── services/
│   │   ├── video_service.py   # Video processing
│   │   └── dataset_service.py # Dataset management
│   └── main.py                # Application entry
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Configuration

Key environment variables (see `.env.example` for full list):

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_PATH` | `../ml-assets/models/best.pt` | Path to model file |
| `DEVICE` | `auto` | Device (auto/cpu/cuda) |
| `CONFIDENCE_THRESHOLD` | `0.25` | Detection confidence |
| `FORCE_FP32` | `true` | Force FP32 precision |

**Note:** In Docker, `MODEL_PATH` is `/app/ml-assets/models/best.pt`.

## Usage Examples

```bash
# Health check
curl http://localhost:8000/v1/health

# Image inference
curl -X POST -F "file=@image.jpg" \
  "http://localhost:8000/v1/inference/image?confidence=0.25"

# Get annotated image
curl -X POST -F "file=@image.jpg" \
  "http://localhost:8000/v1/inference/image/annotated" \
  --output annotated.jpg
```

## License

MIT License - See [root LICENSE](../README.md#license)
