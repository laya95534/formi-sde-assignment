import time
from threading import Lock


class TokenBucketLimiter:

    def __init__(
        self,
        max_requests_per_minute: int,
        max_tokens_per_minute: int,
    ):
        self.max_requests = max_requests_per_minute
        self.max_tokens = max_tokens_per_minute

        self.available_requests = float(max_requests_per_minute)
        self.available_tokens = float(max_tokens_per_minute)

        self.last_refill = time.time()

        self.lock = Lock()

    def _refill(self):
        now = time.time()

        elapsed = now - self.last_refill

        refill_ratio = elapsed / 60

        self.available_requests = min(
            self.max_requests,
            self.available_requests + (
                self.max_requests * refill_ratio
            ),
        )

        self.available_tokens = min(
            self.max_tokens,
            self.available_tokens + (
                self.max_tokens * refill_ratio
            ),
        )

        self.last_refill = now

    def can_consume(
        self,
        estimated_tokens: int,
    ) -> bool:

        with self.lock:
            self._refill()

            return (
                self.available_requests >= 1
                and self.available_tokens >= estimated_tokens
            )

    def consume(
        self,
        estimated_tokens: int,
    ) -> bool:

        with self.lock:
            self._refill()

            if (
                self.available_requests < 1
                or self.available_tokens < estimated_tokens
            ):
                return False

            self.available_requests -= 1
            self.available_tokens -= estimated_tokens

            return True