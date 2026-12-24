"""Per-session ByteTrack tracking and a simple "getting closer" heuristic."""
import time
from collections import deque
from types import SimpleNamespace

import numpy as np

from app.ml.postprocessing import RawDetection, iou


class _Boxes:
    """Minimal array container in the shape Ultralytics' BYTETracker expects."""

    def __init__(self, xyxy, conf, cls):
        self.xyxy, self.conf, self.cls = xyxy, conf, cls

    @property
    def xywh(self):
        out = self.xyxy.copy()
        out[:, 2:] -= out[:, :2]
        out[:, :2] += out[:, 2:] / 2
        return out

    def __getitem__(self, index):
        return _Boxes(self.xyxy[index], self.conf[index], self.cls[index])

    def __len__(self):
        return len(self.conf)


class SessionTracker:
    def __init__(self):
        from ultralytics.trackers.byte_tracker import BYTETracker

        self.tracker = BYTETracker(SimpleNamespace(
            track_high_thresh=0.3, track_low_thresh=0.1, new_track_thresh=0.3,
            track_buffer=15, match_thresh=0.85, fuse_score=True))
        self.sizes: dict[int, deque] = {}

    def update(self, detections: list[RawDetection]) -> None:
        """Assign track_id to detections in place."""
        names = sorted({d.class_name for d in detections})
        boxes = _Boxes(
            np.array([d.box for d in detections], np.float32).reshape(-1, 4),
            np.array([d.confidence for d in detections], np.float32),
            np.array([names.index(d.class_name) for d in detections], np.float32))
        for row in self.tracker.update(boxes):
            box, track_id = row[:4], int(row[4])
            best = max(detections, key=lambda d: iou(d.box, box), default=None)
            if best is not None and best.track_id is None and iou(best.box, box) > 0.5:
                best.track_id = track_id

    def is_approaching(self, detection: RawDetection, now: float | None = None) -> bool:
        """True when a tracked box grew steadily. Camera movement also causes this."""
        if detection.track_id is None:
            return False
        now = time.monotonic() if now is None else now
        history = self.sizes.setdefault(detection.track_id, deque(maxlen=5))
        history.append((now, detection.box[3] - detection.box[1]))
        recent = [height for stamp, height in history if now - stamp <= 4.0]
        if len(self.sizes) > 200:
            self.sizes.pop(next(iter(self.sizes)))
        if len(recent) < 3:
            return False
        rising = sum(b > a for a, b in zip(recent, recent[1:]))
        return recent[-1] >= 1.2 * recent[0] and rising >= len(recent) - 2
