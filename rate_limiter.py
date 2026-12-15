"""Thread-safe sliding-window rate limiter."""
import time
from collections import defaultdict, deque
from threading import Lock


class RateLimiter:
    def __init__(self, max_requests: int = 5, window_seconds: float = 60):
        if max_requests <= 0 or window_seconds <= 0:
            raise ValueError("max_requests and window_seconds must be positive")

        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests = defaultdict(deque)
        self._lock = Lock()

    def is_allowed(self, user_id: str) -> bool:
        now = time.monotonic()

        with self._lock:
            timestamps = self._requests[user_id]
            self._remove_expired(timestamps, now)

            if len(timestamps) >= self.max_requests:
                return False

            timestamps.append(now)
            return True

    def get_remaining_requests(self, user_id: str) -> int:
        now = time.monotonic()

        with self._lock:
            timestamps = self._requests[user_id]
            self._remove_expired(timestamps, now)
            return self.max_requests - len(timestamps)

    def _remove_expired(self, timestamps, now):
        while timestamps and now - timestamps[0] >= self.window_seconds:
            timestamps.popleft()
