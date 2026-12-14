import threading
import time
from collections import deque

from jwt_utils import decode_token


def extract_and_decode_token(request):
    token = request.headers.get("Authorization")
    if not token:
        print("No token provided")
        raise Exception("Unauthorized action")
    if token.startswith("Bearer"):
        token = token.split(" ")[1]
    decode_token(token)
    return token


class RateLimiter:
    # Fenêtre glissante en mémoire, une file d'événements par clé (ex. IP du client).
    # Sans clé, la limite est globale. Thread-safe, mais propre au processus : 1 seul worker gunicorn.

    def __init__(self, max_events, window_seconds):
        self.max_events = max_events
        self.window_seconds = window_seconds
        self.events = {}
        self.lock = threading.Lock()
        self.last_cleanup = time.monotonic()

    def _purge(self, key, now):
        queue = self.events.get(key)
        while queue and queue[0] <= now - self.window_seconds:
            queue.popleft()
        return queue

    def _cleanup(self, now):
        if now - self.last_cleanup < self.window_seconds:
            return
        self.last_cleanup = now
        for key in list(self.events):
            if not self._purge(key, now):
                del self.events[key]

    def is_limited(self, key=None):
        with self.lock:
            queue = self._purge(key, time.monotonic())
            return bool(queue) and len(queue) >= self.max_events

    def hit(self, key=None):
        with self.lock:
            now = time.monotonic()
            self._cleanup(now)
            self.events.setdefault(key, deque()).append(now)
            self._purge(key, now)

    def reset(self):
        with self.lock:
            self.events.clear()
