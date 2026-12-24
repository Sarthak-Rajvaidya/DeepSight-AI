# AI models

**No model was trained for this project.** All weights are pretrained.

## Object detection: YOLO11n
The nano YOLO11 model, trained by Ultralytics on COCO (80 classes). One network pass over the image
(resized to 640) predicts boxes, classes and confidences; low-confidence boxes are removed using the
threshold from Settings and overlapping boxes are merged (non-maximum suppression).
Published COCO accuracy figures are Ultralytics' and say nothing about performance for this use.

Relevant classes: person, bicycle, car, motorcycle, bus, truck, train, traffic light, stop sign, bench,
chair, backpack, handbag, suitcase, potted plant, fire hydrant, parking meter, dog, and a few others.
**Not in COCO:** pothole, stairs, door, stone, box, kerb, road, footpath, most traffic signs.

## Tracking: ByteTrack
Links boxes across frames, including low-scoring ones, giving stable IDs used to avoid duplicate history
rows and to notice a growing box. At about 1–2 frames per second, IDs may switch for fast objects.

## Approaching-vehicle heuristic
Box height up at least 20 % over 3 or more sightings within 4 s. It cannot distinguish a vehicle moving
towards the user from the user walking towards a parked one, and it reacts too slowly for collision warning.

## Traffic light colour
HSV thresholds on the detected box, looking for one compact bright blob (position is checked for vertical
housings). Ambiguous gives UNKNOWN. A state is "verified" after 3 consecutive matching frames.
Likely failures: night glare, arrows, LED flicker, distant lights, coloured surroundings.

## OCR: EasyOCR
1. Grayscale, resize and CLAHE contrast enhancement.
2. CRAFT network finds text regions.
3. A CRNN reads each region and returns a confidence.
4. Regions under 0.30 are discarded; the rest are sorted into reading order.
5. The same text in one session is not re-announced for 30 s.

`OCR_LANGUAGES=en,hi` would load the Devanagari recogniser (untested here).

## Distance estimation
Pinhole camera model: `distance = real height × focal length (px) / box height (px)`.
- Focal length comes from calibration, otherwise from an assumed 65° horizontal field of view.
- The reported range combines uncertainty in object height, focal length and box edges. It is a
  heuristic error band, not a statistical confidence interval.
- "unavailable" when the class has no reference size, the box touches the top or bottom edge, is under
  24 px, or the result exceeds 15 m.
- Seated or bending people, children and unusual vehicles give wrong results. Portrait images make the
  horizontal-FOV assumption worse.

Better options for future work: stereo camera, depth sensor or LiDAR (returning `status: "measured"`),
or a monocular depth network calibrated against ground truth.

## Adding a custom model
1. Collect and label a licensed dataset (for example RDD2022 for potholes); keep a separate test set.
2. `yolo detect train data=data.yaml model=yolo11n.pt epochs=100 imgsz=640`
3. Report precision, recall and mAP on the test set.
4. Copy `best.pt` to `backend/weights/`, set `CUSTOM_MODEL_PATHS`.
5. Make class names match those in `obstacle_service.py` or `sign_service.py`.
