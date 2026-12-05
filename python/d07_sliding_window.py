"""Drill 7: a per-key sliding-window-log limiter."""
import time
from collections import defaultdict, deque


class SlidingWindowLimiter:
    def __init__(self, limit, window, clock=time.monotonic):
        """At most `limit` calls per key in any `window` seconds."""
        self.limit, self.window, self.clock = limit, window, clock
        self.hits = defaultdict(deque)

    def allow(self, key):
        now = self.clock()
        q = self.hits[key]
        while q and q[0] <= now - self.window:  # evict expired timestamps
            q.popleft()
        if len(q) >= self.limit:
            return False  # rejected calls are not recorded
        q.append(now)
        return True
