from collections import deque
from jwt_utils import decode_token
import threading
import time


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

    def __init__(self, max_events, window_seconds):
        self.max_events = max_events
        self.window_seconds = window_seconds
        self.events = deque()
        self.lock = threading.Lock()

    def _purge(self, now):
        while self.events and self.events[0] <= now - self.window_seconds:
            self.events.popleft()

    def is_limited(self):
        with self.lock:
            self._purge(time.monotonic())
            return len(self.events) >= self.max_events

    def hit(self):
        with self.lock:
            now = time.monotonic()
            self._purge(now)
            self.events.append(now)
