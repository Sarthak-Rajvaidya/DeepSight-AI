# Roadmap

| Phase | Work | Done when |
|---|---|---|
| 0 (current) | Detection, OCR, voice, history, basic analysis | tests pass |
| 1 Measure | Record your own consented footage; label it; measure detection, light-colour and distance error; try a real webcam on Windows | results table in the report |
| 2 Obstacles | Train pothole, stair and kerb models | precision/recall on an unseen test set |
| 3 Traffic | Trained light and Indian traffic sign models; crossing detection | evaluated by day and night |
| 4 Depth | Stereo or depth camera via `DistanceProvider` | error measured by range band |
| 5 Access | Hindi and Marathi, keyboard and screen-reader audit | tested with a screen reader |
| 6 Field | Mobile or wearable client, authentication, supervised user study with ethics approval and a sighted guide | study report |

Long-range (50 m, 100 m) vehicle awareness stays a research question until measured with suitable
cameras and ground truth.
