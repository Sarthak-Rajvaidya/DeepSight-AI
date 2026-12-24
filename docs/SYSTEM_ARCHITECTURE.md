# System architecture

```mermaid
flowchart TD
  CAM[Camera or image] --> UI[React app]
  UI -->|REST multipart / WebSocket JPEG| API[FastAPI]
  API --> PRE[Validate and decode]
  PRE --> YOLO[YOLO11n + optional custom models]
  YOLO --> TRK[ByteTrack, per session]
  TRK --> OBS[Position, path, approaching]
  TRK --> TL[Traffic light colour + temporal check]
  OBS --> DIST[Distance estimate]
  DIST --> PRI[Prioritise, build sentences, suppress repeats]
  TL --> PRI
  PRI --> UI
  UI --> TTS[Browser speech]
  PRI --> DB[(PostgreSQL)]
  UI -->|on request| OCR[EasyOCR] --> UI
```
OCR is deliberately outside the frame loop: it takes seconds on a CPU and would delay hazard alerts.

## Replaceable parts
| Component | File in `backend/app/` | Swap by |
|---|---|---|
| Detector | `services/detection_service.py` | implement `Detector.detect` |
| Extra models | `ml/model_loader.py` | `CUSTOM_MODEL_PATHS` |
| Distance / depth | `services/distance_service.py` | implement `DistanceProvider` |
| Traffic light | `services/traffic_service.py` | replace `classify_light` |
| OCR | `services/ocr_service.py` | keep the `read()` result shape |
| Speech | `services/audio_service.py` | implement `SpeechBackend` |
| Languages | `services/audio_service.py` | add a `MESSAGES` catalogue (and extend the settings schema) |

## State
Each camera stream has a session (tracker, light verifier, repeat suppression) held in memory for up to
120 s of inactivity, at most 32 sessions. Run **one** server process: sessions are not shared between workers.

## Failure behaviour
| Failure | Behaviour |
|---|---|
| Camera disconnects | loop stops, boxes cleared, spoken warning |
| 3 consecutive inference or network errors | boxes cleared, spoken warning |
| No result for 6 s (hung backend) | spoken warning |
| Model not loaded | HTTP 503, health "degraded" |
| Database down | detection and OCR continue, `persisted: false` |
| Invalid or oversized image | HTTP 400 / 413 |

## Security
Upload size and pixel limits, image format allow-list, CORS and WebSocket origin checks, secrets via `.env`.
**No authentication**: anyone who can reach the port can read and delete history.
