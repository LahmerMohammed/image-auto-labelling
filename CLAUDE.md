# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Image auto-labeling system that uses local LLM inference (Ollama with gemma3:12b model) to automatically generate labels for uploaded images. Users upload images via REST API, queue jobs for processing, and download results as CSV with labels and confidence scores.

## Architecture

**Async Job Processing Pattern:**
- Flask API receives requests and creates jobs with in-memory storage (dictionary with threading lock)
- Background worker thread processes queued jobs sequentially
- Job lifecycle: `created` → `queued` → `running` → `completed`/`failed`/`canceled`

**Data Flow Pipeline:**
1. **Upload**: Validate and store images by file extension (.jpg, .jpeg, .png, .webp)
2. **Preprocess**: Load → RGB conversion → Resize (max 640px) → Save as JPEG
3. **Inference**: Send base64 images to Ollama, get JSON with label + confidence
4. **Postprocess**: Normalize labels (synonym mapping: person/people/man/woman → "human")
5. **Export**: Generate CSV with columns: image_id, filename, label, confidence, width, height

**File Structure:**
- Uploads: `data/uploads/{job_id}/{image_hash}.{ext}`
- Processed: `data/uploads/{job_id}/processed/{image_hash}.jpg`
- Exports: `data/exports/{job_id}.csv`

## Key Files

| File | Purpose |
|------|---------|
| `backend/app/jobs.py` | JobManager class - job orchestration with background thread |
| `backend/app/api.py` | REST endpoints (5 routes under /api prefix) |
| `backend/app/pipeline/inference.py` | Ollama integration, base64 encoding, JSON parsing |
| `backend/app/pipeline/preprocess.py` | Image resize/RGB conversion |
| `backend/app/pipeline/postprocess.py` | Label normalization, annotation records |
| `backend/app/pipeline/export.py` | CSV generation |
| `backend/app/models.py` | Dataclasses: Job, ImageAsset, PreprocessResult, InferenceResult, AnnotationRecord |
| `backend/app/config.py` | Config: upload_dir, export_dir, max file size 50MB |

## Commands

```bash
# Development setup (from backend/ directory)
chmod +x dev_setup.sh
./dev_setup.sh

# Manual setup
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Unix
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run server
cd backend
python run.py
# Server runs on http://localhost:5000

# Run tests
cd backend
pytest tests/
pytest tests/test_api.py  # Single file
pytest tests/ -q  # Quiet mode

# Lint
flake8 app/
```

## API Endpoints

Base URL: `http://localhost:5000/api`

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/jobs` | Create job + upload images (multipart/form-data, field: `files`) |
| POST | `/jobs/{job_id}/run` | Queue job for processing |
| POST | `/jobs/{job_id}/cancel` | Cancel job (only if created/queued) |
| GET | `/jobs/{job_id}` | Get status; returns CSV directly when completed |
| GET | `/health` | Health check |

## Configuration Constants

- Max upload size: 50 MB
- Image resize limit: 640px max side
- Output format: JPEG quality 95
- Default Ollama model: `gemma3:12b`
- Webhook timeout: 5 seconds (best-effort, no retry)

## Design Notes

- **In-memory storage**: Jobs lost on server restart (not durable)
- **Single background thread**: One job at a time (simple but not scalable)
- **Thread-safe**: Uses `threading.Lock()` for job state mutations
- **No authentication/CORS**: Backend-only implementation currently
- **Inference prompt**: Returns JSON with 'label' and 'confidence' (0-1 float) for primary subject

## Frontend Mission

Create a Nuxt 3 + TailwindCSS frontend using shadcn-vue with:
- Clean, user-friendly step-by-step interface
- Image upload with drag-and-drop
- Job progress tracking with loading states
- Results display and CSV download
- Proper error handling and user feedback
