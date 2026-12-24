# DeepSight AI
**Intelligent vision-based assistive system for visually impaired people** (engineering prototype)

> **Safety disclaimer.** This is a research prototype. It can miss hazards, mislabel objects and be badly
> wrong about distance. It is **not** a replacement for a white cane, guide dog or trained mobility
> assistance, it has not been validated with users, and it must never be used to decide when to cross a road.

## Problem statement
Visually impaired people often lack timely information about vehicles, people, obstacles, signals and
written text around them. DeepSight AI explores whether an ordinary camera, pretrained vision models and
spoken feedback can supply part of that information.

## Objectives
1. Detect relevant objects from a camera or image in near real time.
2. Report where they are and, where defensible, roughly how far.
3. Read visible text aloud.
4. Speak the most safety-relevant information first, without repetition.
5. Keep every AI component replaceable for future research.

## Features
See [PROJECT_STATUS.md](PROJECT_STATUS.md) for what is IMPLEMENTED, PARTIALLY IMPLEMENTED and PLANNED.

## Architecture
```
Camera / image -> React UI -> FastAPI -> YOLO11n -> ByteTrack -> position, path, distance, light colour
                                      -> EasyOCR (on request)
                   speech <- React <- prioritised alerts          -> PostgreSQL (labels and text only)
```
Details: [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md)

## Technology stack
React, Vite, Tailwind CSS, Axios, React Router, Recharts, Lucide · Python 3.12, FastAPI, Pydantic,
SQLAlchemy, Alembic · PostgreSQL · Ultralytics YOLO11n, ByteTrack, EasyOCR, PyTorch, OpenCV · Browser SpeechSynthesis

## Installation
Prerequisites: **Python 3.12**, **Node.js 20.19+ or 22.12+**, **PostgreSQL 14+** (or Docker Desktop), Git.
Allow several GB of disk for PyTorch.

### 1. PostgreSQL
Docker: `docker compose up -d`

Native install: `psql -U postgres -f database/create_database.sql`

### 2. Backend (Windows PowerShell)
```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python ..\scripts\download_models.py
alembic upgrade head
uvicorn app.main:app --port 8000
```
Linux/macOS: `python3.12 -m venv .venv && . .venv/bin/activate`, `cp .env.example .env`, then the same commands.
If PowerShell blocks activation: `Set-ExecutionPolicy -Scope Process RemoteSigned`.
`scripts/setup_windows.ps1` runs the install steps in one go.

### 3. Frontend (second terminal)
```bash
cd frontend
npm ci
npm run dev
```
Open **http://localhost:5173**. Camera access works on `localhost` or HTTPS only.

No webcam? Use **Upload image** or the **demo mode** buttons (real inference on bundled images).

### Model installation
`backend/weights/yolo11n.pt` is included. EasyOCR weights (about 93 MB) download once through
`scripts/download_models.py`. See [backend/weights/README.md](backend/weights/README.md).

### Optional: NVIDIA GPU
Replace the CPU build of PyTorch using the command for your CUDA version from
https://pytorch.org/get-started/locally/. `DEVICE=auto` then selects the GPU. *Not tested during development.*

## API documentation
Interactive docs at http://localhost:8000/docs. Summary in [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md).

## Testing
```bash
cd backend
python -m pytest          # 26 tests; real models, real PostgreSQL database deepsight_test (wiped)
cd ../frontend && npm run build
```
Database tests are skipped if PostgreSQL is unreachable, so check the pass count.
Set `TEST_DATABASE_URL` to use another database; its name must end in `_test`.

Browser end-to-end test (**deletes stored history**; backend and `npm run dev` running):
```bash
pip install playwright opencv-python-headless && playwright install chromium
python tests/e2e_test.py
```

## Using it
- **Live Detection:** Open camera, then Start detection. Boxes, alerts and speech update each frame.
- **Left/right** assume the camera looks *away* from the user. For a selfie webcam, turn on *Swap left and right* in Settings.
- **Distance** is a rough range from assumed object sizes. Calibrate with `scripts/calibrate_camera.py`.

## Limitations
- COCO classes only: **no potholes, stairs, doors, kerbs, stones, loose boxes, roads or footpaths**.
- Only the *stop* traffic sign is recognised.
- Traffic light state is colour analysis, tested on drawn images only.
- Distance is unvalidated. No 50 m or 100 m capability is claimed.
- Silence never means the path is clear.
- English only. OCR struggles with stylised, small, angled or poorly lit text.
- No authentication: run on your own machine or a trusted network only.

## Privacy
Images are processed in memory and not written to disk by the backend. Detected labels, boxes, alerts and
recognised **text** are stored for 30 days (configurable). Recognised text can be personal; turn off
*Save history* or use *Delete history*. No face recognition or location tracking.

## Future scope
[docs/IMPLEMENTATION_ROADMAP.md](docs/IMPLEMENTATION_ROADMAP.md) · [docs/FUTURE_FEATURES.md](docs/FUTURE_FEATURES.md)

## Licence
AGPL-3.0, because the project is built on Ultralytics YOLO (AGPL-3.0). Closed-source or commercial use
needs a licence from Ultralytics or a different detector.
