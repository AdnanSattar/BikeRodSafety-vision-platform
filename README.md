# RodSafe - Bike Safety Rod Detection Platform

Real-time detection of thin vertical bike safety rods using YOLOv8, built for edge deployment. This platform demonstrates production-grade ML inference with a containerized FastAPI backend and Next.js frontend, trained on an extremely limited dataset of 44 images.

The system addresses the challenging problem of detecting high aspect-ratio objects (thin rods) under severe data scarcity, achieving practical detection performance through careful training configuration and numerical stability optimizations.

## Project Status

**Stable** - Core inference pipeline complete. Training orchestration is stub implementation (CLI command generation only).

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Compose                           │
├─────────────────┬─────────────────┬─────────────────────────────┤
│   Frontend      │    Backend      │    nginx (optional)         │
│   Next.js 14    │    FastAPI      │    Reverse Proxy            │
│   Port 3000     │    Port 8000    │    Port 80                  │
├─────────────────┴─────────────────┴─────────────────────────────┤
│                      ml-assets (volume, read-only)              │
│                   Models │ Datasets │ Experiments               │
└─────────────────────────────────────────────────────────────────┘
```

- **Backend**: FastAPI with YOLOv8 inference engine, supporting PyTorch and ONNX models
- **Frontend**: Next.js 14 with App Router, TanStack Query, Zustand, shadcn/ui
- **Deployment**: Docker Compose with optional nginx reverse proxy and GPU support

## Key Features

- **Image & Video Inference**: Upload images or videos for object detection
- **NDJSON Streaming**: Real-time detection results for video processing
- **Model Hot-Reload**: Update models without container restart
- **FP32 Precision**: Numerical stability for thin object bounding boxes
- **Graceful Degradation**: Backend starts without model; reports status via readiness endpoint
- **Multi-Format Support**: PyTorch (.pt) and ONNX (.onnx) models

## User Interface

### Dashboard
![Dashboard](assets/dashbordUI.png)

### Inference
![Inference](assets/inferanceUI.png)

### Training
![Training](assets/trainingUI.png)

### Metrics
![Metrics](assets/MetricsUI.png)

## How to Run

### Prerequisites

- Docker and Docker Compose v2+
- 4GB RAM minimum
- GPU optional (works on CPU)

### Quick Start

```bash
# Clone repository
git clone https://github.com/AdnanSattar/BikeRodSafety-vision-platform.git
cd BikeRodSafety-vision-platform

# Copy environment template
cp .env.example .env

# Place your trained model
cp /path/to/your/best.pt ml-assets/models/best.pt

# Start services
docker compose up --build
```

### Model Setup

Place a YOLOv8 model in `ml-assets/models/`:

```bash
# Copy your trained model
cp /path/to/your/best.pt ml-assets/models/best.pt
```

**Supported formats:**
- `.pt` - PyTorch weights (recommended)
- `.onnx` - ONNX Runtime format

**If model is missing:** Backend starts successfully but inference returns an error. Health endpoint (`/v1/health`) passes; readiness endpoint (`/v1/ready`) reports model status.

### Start Commands

| Command | Description |
|---------|-------------|
| `docker compose up --build` | CPU mode, backend + frontend |
| `docker compose --profile full up --build` | With nginx reverse proxy |
| `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build` | GPU mode (Linux) |
| `docker compose up -d --build` | Detached mode |
| `docker compose down` | Stop all services |

### Access Points

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Web interface |
| Backend API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Swagger UI |
| ReDoc | http://localhost:8000/redoc | Alternative docs |

**With nginx (`--profile full`):**

| Service | URL | Description |
|---------|-----|-------------|
| Unified Access | http://localhost | Frontend via nginx |
| API via nginx | http://localhost/v1/* | Backend routes |

### Platform Compatibility

| Platform | GPU Support | Notes |
|----------|-------------|-------|
| Windows (PowerShell) | No | CPU inference only |
| Windows (WSL2) | Yes* | Requires WSL2 GPU passthrough |
| Linux | Yes | Requires nvidia-container-toolkit |
| macOS | No | CPU inference only |

*GPU on WSL2 requires NVIDIA drivers and CUDA configured in WSL.

## Model & ML Details

### Training Configuration

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Base Model | YOLOv8n | Better recall, faster inference |
| Input Size | 640×640 | Standard YOLO resolution |
| Precision | FP32 | Prevents NaN loss with thin boxes |
| Augmentation | Mosaic only | No mixup (limited data) |
| Early Stopping | Enabled | Prevents overfitting |

### Model Comparison

| Model | Params | Precision | Recall | mAP@50 | Inference |
|-------|--------|-----------|--------|--------|-----------|
| YOLOv8s | 11.1M | 0.91 | 0.69 | 0.75 | ~76ms |
| YOLOv8n | 3.0M | 0.75 | 0.71 | 0.72 | ~18ms |

**Selected: YOLOv8n** - Better recall and 4× faster inference. Precision tradeoff acceptable for this use case.

### Performance Metrics

| Metric | Value |
|--------|-------|
| Precision | 0.75 |
| Recall | 0.71 |
| mAP@50 | 0.72 |
| Inference | ~11ms/frame (GPU) |

![Inference Demo](assets/demo_inference_1.png)

## Deployment Artifacts

### Supported Formats

| Format | Extension | Use Case |
|--------|-----------|----------|
| PyTorch | `.pt` | Development, training |
| ONNX | `.onnx` | Cross-platform deployment |

### ONNX Export

```bash
# Export trained model to ONNX
yolo export model=ml-assets/models/best.pt format=onnx opset=12 simplify=True
```

### TensorRT (Optional)

TensorRT optimization is not included but compatible. Export to ONNX first, then use TensorRT tools for further optimization on target hardware.

## Limitations & Failure Modes

### Known Limitations

1. **Data Scarcity**: Trained on 44 images; expect reduced generalization to novel scenes
2. **Thin Object Challenge**: High aspect-ratio boxes prone to regression instability
3. **Training UI**: Stub implementation only; generates CLI commands but does not execute training
4. **Single Model**: Only one model can be loaded at a time
5. **No Authentication**: API endpoints are unauthenticated

### Failure Modes

| Scenario | Behavior |
|----------|----------|
| Model file missing | Backend starts; inference returns 503 with error message |
| Invalid model format | Backend fails to start with clear error |
| GPU unavailable (when requested) | Falls back to CPU if `DEVICE=auto` |
| Large video upload | May timeout; use streaming endpoint for long videos |
| Concurrent training requests | Training is stub; no actual concurrency issues |

### Out of Scope

- Multi-model inference
- Batch processing API
- User authentication
- Persistent storage for results
- Real-time camera streaming

## Repository Structure

```
BikeRodSafety-vision-platform/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/v1/         # API routes (health, inference, training)
│   │   ├── core/           # Config, logging, device management
│   │   ├── ml/             # Model loader, inference engine
│   │   ├── schemas/        # Pydantic models
│   │   └── services/       # Video processing, dataset management
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # Next.js application
│   ├── app/                # Pages (dashboard, inference, training, metrics)
│   ├── components/         # UI components (shadcn/ui based)
│   ├── lib/                # API client, hooks, stores, types
│   └── Dockerfile
├── ml-assets/              # ML artifacts (volume mounted)
│   ├── models/             # Trained models (.pt, .onnx) - gitignored
│   ├── datasets/           # Training data (YOLO format)
│   └── experiments/        # Training scripts
├── nginx/                  # Reverse proxy configuration
├── assets/                 # Documentation images
├── docs/                   # Additional documentation
├── docker-compose.yml      # Main compose file
├── docker-compose.gpu.yml  # GPU override
└── .env.example            # Environment template
```

## API Usage

### Health Check

```bash
curl http://localhost:8000/v1/health
```

### Run Inference

```bash
curl -X POST http://localhost:8000/v1/inference/image \
  -F "file=@test_image.jpg" \
  -F "confidence=0.25"
```

### Get Annotated Image

```bash
curl -X POST http://localhost:8000/v1/inference/image/annotated \
  -F "file=@test_image.jpg" \
  --output result.jpg
```

## Training

Training scripts are provided for reproducibility:

```bash
# Windows PowerShell
.\ml-assets\experiments\train.ps1 -MODEL yolov8n.pt

# Linux / WSL
./ml-assets/experiments/train.sh yolov8n.pt
```

Key training decisions documented in scripts:
- FP32 precision (AMP disabled to prevent NaN loss)
- 640px input resolution
- Mosaic augmentation only
- Early stopping enabled

## Development

### Local Development (without Docker)

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

### Environment Variables

See `.env.example` for all configuration options. Key variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_PATH` | `/app/ml-assets/models/best.pt` | Model path in container |
| `DEVICE` | `auto` | Compute device (auto/cpu/cuda) |
| `CONFIDENCE_THRESHOLD` | `0.25` | Detection threshold |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend URL for frontend |
## License

MIT License

Copyright (c) 2024 Adnan Sattar

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit changes (`git commit -m "Add your feature"`)
4. Push to branch (`git push origin feature/your-feature`)
5. Open a Pull Request

For issues or questions, open a GitHub issue.
