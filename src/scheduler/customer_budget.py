from collections import defaultdict
from threading import Lock


class CustomerBudgetManager:

    def __init__(self):

        self.customer_limits = {
            "default": 20000,
        }

        self.customer_usage = defaultdict(int)

        self.lock = Lock()

    def set_customer_limit(
        self,
        customer_id: str,
        token_limit: int,
    ):
        with self.lock:
            self.customer_limits[customer_id] = token_limit

    def can_consume(
        self,
        customer_id: str,
        estimated_tokens: int,
    ) -> bool:

        with self.lock:

            current_usage = self.customer_usage[customer_id]

            limit = self.customer_limits.get(
                customer_id,
                self.customer_limits["default"],
            )

            return (
                current_usage + estimated_tokens
            ) <= limit

    def consume(
        self,
        customer_id: str,
        estimated_tokens: int,
    ) -> bool:

        with self.lock:

            current_usage = self.customer_usage[customer_id]

            limit = self.customer_limits.get(
                customer_id,
                self.customer_limits["default"],
            )

            if (
                current_usage + estimated_tokens
            ) > limit:
                return False

            self.customer_usage[customer_id] += estimated_tokens

            return True

    def release(
        self,
        customer_id: str,
        estimated_tokens: int,
    ):

        with self.lock:

            self.customer_usage[customer_id] = max(
                0,
                self.customer_usage[customer_id] - estimated_tokens,
            )