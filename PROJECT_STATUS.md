# Implementation status

## Summary
The application lists 29 features: **9 IMPLEMENTED, 6 PARTIALLY IMPLEMENTED, 14 PLANNED**.
Counting a partial feature as half gives about 41 %. This is a rough feature count, not a measure of
effort or accuracy; the project target was "about 45 %".

"Implemented" means the code path runs and is tested. It does **not** mean accuracy has been validated.

## Priority 1
| Item | Status | Evidence |
|---|---|---|
| React app, FastAPI backend | IMPLEMENTED | `npm run build`, pytest |
| PostgreSQL connection | IMPLEMENTED | migration 0001, database tests |
| YOLO model loading (CPU fallback, status) | IMPLEMENTED | `test_model_initialisation` |
| Image upload detection, results | IMPLEMENTED | `test_image_detection_and_history` |
| Webcam integration, bounding boxes | IMPLEMENTED | browser test with fake camera |
| OCR processing and text extraction | IMPLEMENTED | `test_ocr` |
| Voice announcements | IMPLEMENTED | browser test checks the text sent to speech synthesis |
| Traffic light classification interface | IMPLEMENTED (accuracy: see Priority 2 note) | unit tests, `test_traffic_light_is_verified_over_frames` |
| Detection history in database | IMPLEMENTED | history tests |
| Health and model status APIs | IMPLEMENTED | API tests |

## Priority 2
| Item | Status | What is missing |
|---|---|---|
| Obstacle classification | PARTIALLY IMPLEMENTED | only COCO classes |
| Relative position | IMPLEMENTED | assumes a forward-facing camera |
| Distance estimation | PARTIALLY IMPLEMENTED | approximate; unvalidated; no depth sensor |
| Traffic light state | PARTIALLY IMPLEMENTED | colour heuristic; no real-footage evaluation |
| Traffic sign recognition | PARTIALLY IMPLEMENTED | stop sign only |
| Alert prioritisation | IMPLEMENTED | rules not tested with users |
| Analytics, settings | IMPLEMENTED | |
| WebSocket | PARTIALLY IMPLEMENTED | works; no reconnect or authentication |

## Priority 3 (all PLANNED)
Custom obstacle detection, validated long-range vehicle detection, accurate depth sensing, pedestrian
crossing analysis, currency recognition, indoor navigation, GPS, smart glasses, multilingual assistant,
emergency contacts, scene understanding, mobile app. Also: user authentication.

## What was verified, and how
On Linux, 2 CPU cores (Xeon 2.3 GHz), no GPU:
- 26 backend tests passed with real YOLO and EasyOCR weights and PostgreSQL 16.
- Browser end-to-end test passed in Chromium with a **fake** camera (REST and WebSocket, camera loss,
  denied permission, inference failure, hung backend, phone width).
- Median detection pipeline time on the 810×1080 sample: about 78 ms (excludes upload and database).
- OCR took about 2.5–3.7 s per image. It runs on request, not per frame.

## Not verified
- Running on Windows, with a physical webcam, or with a GPU.
- Audible speech output (the test intercepts the speech call).
- Docker image and Compose file.
- Any accuracy figure: detection, OCR, distance, light colour, approaching-vehicle warning.
- OCR languages other than English.

Observed example of OCR error: the bus in the sample photo reads "cero emisiones"; OCR returned "cerq emisiones".
