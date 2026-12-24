"""Sliding-window rate limiter (in memory, per process).

Good for a single instance. Behind several instances use a shared store (Redis) or the reverse proxy's limits;
see docs/DEPLOYMENT.md. Emergency messages are NOT exempt: limits are generous and the widget keeps the static
emergency numbers visible regardless.
"""
import collections
import threading
import time


class RateLimiter:
    def __init__(self, max_requests: int = 20, window_seconds: float = 60.0, max_keys: int = 10000, clock=time.monotonic):
        self.max_requests = max_requests
        self.window = window_seconds
        self.max_keys = max_keys
        self._clock = clock
        self._hits = collections.OrderedDict()
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = self._clock()
        with self._lock:
            q = self._hits.get(key)
            if q is None:
                if len(self._hits) >= self.max_keys:
                    self._hits.popitem(last=False)  # bound memory
                q = collections.deque()
                self._hits[key] = q
            else:
                self._hits.move_to_end(key)
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.max_requests:
                return False
            q.append(now)
            return True
