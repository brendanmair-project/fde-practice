"""Drill 3: a small API client with retries, backoff and idempotency."""
import random
import time
import uuid
from dataclasses import dataclass, field


@dataclass
class Response:
    status: int
    body: object = None
    headers: dict = field(default_factory=dict)


class RetryError(Exception):
    def __init__(self, attempts, last):
        super().__init__(f"gave up after {attempts} attempts: {last!r}")
        self.attempts = attempts
        self.last = last


RETRYABLE_STATUS = {429} | set(range(500, 600))


class RetryingClient:
    """send(method, url, headers=..., **kw) -> Response is injected so tests need no network."""

    def __init__(self, send, sleep=time.sleep, max_attempts=4, base_delay=0.5,
                 max_delay=8.0, rng=random.random, key_factory=lambda: uuid.uuid4().hex):
        self.send, self.sleep = send, sleep
        self.max_attempts, self.base_delay, self.max_delay = max_attempts, base_delay, max_delay
        self.rng, self.key_factory = rng, key_factory

    def _delay(self, attempt, response):
        retry_after = (response.headers.get("Retry-After") if response else None)
        if retry_after is not None:
            return min(float(retry_after), self.max_delay)
        cap = min(self.max_delay, self.base_delay * 2 ** (attempt - 1))
        return cap * self.rng()  # full jitter

    def request(self, method, url, **kw):
        headers = dict(kw.pop("headers", {}) or {})
        if method.upper() == "POST":
            # one key for every attempt, so a retried POST cannot double-charge
            headers.setdefault("Idempotency-Key", self.key_factory())
        last = None
        for attempt in range(1, self.max_attempts + 1):
            response = None
            try:
                response = self.send(method, url, headers=headers, **kw)
                last = response
            except (ConnectionError, TimeoutError) as exc:
                last = exc
            else:
                if response.status not in RETRYABLE_STATUS:
                    return response  # success, or a 4xx that retrying cannot fix
            if attempt < self.max_attempts:
                self.sleep(self._delay(attempt, response))
        raise RetryError(self.max_attempts, last)
