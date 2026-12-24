# Database schema (PostgreSQL, migration 0001)

```mermaid
erDiagram
  users ||--o| user_settings : has
  users ||--o{ detection_history : owns
  users ||--o{ ocr_history : owns
  users ||--o{ hazard_alerts : owns
  detection_history |o--o{ hazard_alerts : may_reference
```
| Table | Columns |
|---|---|
| users | id, username, created_at (one local profile) |
| user_settings | id, user_id, voice, detection, camera and accessibility preferences, updated_at |
| detection_history | id, user_id, detected_class, confidence, bounding_box (JSON), estimated_distance, distance_status, relative_position, source, timestamp |
| hazard_alerts | id, user_id, detection_id (reserved, currently null), hazard_type, severity, description, confidence, timestamp |
| ocr_history | id, user_id, extracted_text, mean_confidence, language, timestamp |
| system_logs | id, level, component, message, timestamp |

All timestamps are timezone-aware. No images or biometric data are stored. Streams store each tracked
object once and repeat hazard rows at most every 30 s. Rows older than `HISTORY_RETENTION_DAYS` are
deleted when the server starts.
