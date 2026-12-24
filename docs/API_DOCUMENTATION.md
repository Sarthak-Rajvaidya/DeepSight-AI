# API

Base URL `http://localhost:8000`. Full schema: `/docs` or `docs/openapi.json`. No authentication.

| Method | Path | Input | Returns |
|---|---|---|---|
| GET | /api/health | | readiness of models and database |
| GET | /api/models/status | | model names, device, SHA-256, classes, sign support |
| GET | /api/features | | feature status list |
| POST | /api/detection/image | multipart `file` | detections, lights, alerts |
| POST | /api/detection/frame | `file`, `session_id` (8–64 chars) | same, with tracking and repeat suppression |
| POST | /api/ocr/read | `file`, optional `session_id` | text, regions, confidence, announcement |
| POST | /api/traffic/analyze | `file`, optional `session_id` | detection result plus signs and disclaimer |
| GET | /api/history?limit=&offset= | | detections, hazards, OCR |
| DELETE | /api/history | | 204, erases history |
| GET | /api/analytics/summary | | totals, last 7 days, top classes |
| GET / PUT | /api/settings | full settings object | settings, persisted |
| GET | /api/samples, /api/samples/{name} | | demo images |
| WS | /ws/detection?session_id= | binary JPEG | JSON result or `{"error": ...}` |

Errors: 400 invalid image, 413 too large, 422 bad parameters, 503 model or database unavailable.

```bash
curl -F file=@sample_data/street_bus_people.jpg http://localhost:8000/api/detection/image
```
One detection:
```json
{"class_name": "bus", "category": "vehicle", "confidence": 0.94, "box": [3.8, 229.4, 796.2, 728.4],
 "track_id": null, "position": "centre", "in_path": true, "approaching": false,
 "distance": {"status": "estimated", "metres": 3.9, "min_metres": 2.8, "max_metres": 5.1,
              "confidence": "low", "method": "pinhole, assumed field of view", "reason": null}}
```
