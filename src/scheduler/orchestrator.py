from src.scheduler.rate_limiter import TokenBucketLimiter
from src.scheduler.customer_budget import CustomerBudgetManager
from src.scheduler.priority import classify_priority
from src.observability.logger import log_event


class SchedulerOrchestrator:

    def __init__(self):
        self.rate_limiter = TokenBucketLimiter(
            max_requests_per_minute=500,
            max_tokens_per_minute=90000,
        )

        self.customer_budget = CustomerBudgetManager()

    def schedule_interaction(
        self,
        interaction_id: str,
        customer_id: str,
        transcript: str,
        estimated_tokens: int,
    ) -> bool:

        priority = classify_priority(transcript)

        if not self.customer_budget.can_consume(
            customer_id,
            estimated_tokens,
        ):
            log_event(
                "customer_quota_exceeded",
                interaction_id=interaction_id,
                customer_id=customer_id,
            )

            return False

        if not self.rate_limiter.can_consume(
            estimated_tokens,
        ):
            log_event(
                "rate_limit_capacity_exceeded",
                interaction_id=interaction_id,
                customer_id=customer_id,
            )

            return False

        self.customer_budget.consume(
            customer_id,
            estimated_tokens,
        )

        self.rate_limiter.consume(
            estimated_tokens,
        )

        log_event(
            "interaction_scheduled",
            interaction_id=interaction_id,
            customer_id=customer_id,
            priority=priority.value,
            estimated_tokens=estimated_tokens,
        )

        return True