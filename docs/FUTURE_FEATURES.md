# Planned features and their extension points

None of these is implemented.

| Feature | Start at | Main need or risk |
|---|---|---|
| Potholes, stairs, doors | `CUSTOM_MODEL_PATHS` | labelled data |
| Roads and footpaths | new segmentation service | pixel labels |
| Indian currency | custom classifier and endpoint | must refuse when unsure |
| Indoor navigation, room identification | new service, OCR for door signs | localisation method |
| Pedestrian crossing detection | custom model + `traffic_service.py` | must never grant permission to cross |
| Emergency button, contacts | new route and UI | reliable delivery, consent |
| GPS sharing | browser geolocation | opt-in, short retention |
| Hindi, Marathi | `audio_service.MESSAGES`, settings schema | native-speaker review |
| Scene description | vision-language service | hallucinations; label as unverified |
| Face recognition | separate, off by default | explicit consent, deletion, legal review |
| Smart glasses, mobile app | same REST / WebSocket API | authentication, HTTPS, battery |
| Cloud inference | implement `Detector` remotely | latency, offline fallback, image privacy |
| Server-side speech | `SpeechBackend` | |
