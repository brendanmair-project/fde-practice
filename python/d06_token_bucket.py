"""Drill 6: a token-bucket rate limiter with an injectable clock."""
import time


class TokenBucket:
    def __init__(self, rate, capacity, clock=time.monotonic):
        """rate tokens per second, holding at most capacity."""
        self.rate, self.capacity, self.clock = rate, capacity, clock
        self.tokens = float(capacity)
        self.updated = clock()

    def _refill(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now

    def allow(self, n=1):
        self._refill()
        if n <= self.tokens:
            self.tokens -= n
            return True
        return False

    def wait_time(self, n=1):
        """Seconds until n tokens are available (0 if they are now)."""
        self._refill()
        return max(0.0, (n - self.tokens) / self.rate)
