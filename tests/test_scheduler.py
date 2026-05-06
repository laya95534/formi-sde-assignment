from src.scheduler.rate_limiter import TokenBucketLimiter
from src.scheduler.priority import classify_priority, JobPriority
from src.scheduler.customer_budget import CustomerBudgetManager


def test_rate_limiter_consumes_capacity():
    limiter = TokenBucketLimiter(
        max_requests_per_minute=10,
        max_tokens_per_minute=1000,
    )

    assert limiter.consume(100) is True


def test_priority_classification():
    priority = classify_priority(
        "Customer requested callback tomorrow"
    )

    assert priority == JobPriority.HIGH


def test_customer_budget_limit():
    manager = CustomerBudgetManager()

    allowed = manager.consume(
        "customer_a",
        1000,
    )

    assert allowed is True