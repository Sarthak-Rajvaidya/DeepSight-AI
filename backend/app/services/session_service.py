"""In-memory state for one camera stream. Never persisted; no frames are kept."""
import threading
import time
from collections import OrderedDict

from app.services.audio_service import DuplicateSuppressor
from app.services.tracking_service import SessionTracker
from app.services.traffic_service import TemporalVerifier

TTL_SECONDS = 120
MAX_SESSIONS = 32


class StreamSession:
    def __init__(self):
        self.tracker = SessionTracker()
        self.lights: dict[str, TemporalVerifier] = {}
        self.suppressor = DuplicateSuppressor()
        self.logged_tracks: set[int] = set()
        self.alert_log: dict[str, float] = {}
        self.spoken_text: dict[str, float] = {}
        self.last_seen = time.monotonic()
        self.lock = threading.Lock()


class SessionStore:
    def __init__(self):
        self._sessions: OrderedDict[str, StreamSession] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, session_id: str) -> StreamSession:
        now = time.monotonic()
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None or now - session.last_seen > TTL_SECONDS:
                session = self._sessions[session_id] = StreamSession()
            session.last_seen = now
            self._sessions.move_to_end(session_id)
            while len(self._sessions) > MAX_SESSIONS:
                self._sessions.popitem(last=False)
            return session


sessions = SessionStore()
