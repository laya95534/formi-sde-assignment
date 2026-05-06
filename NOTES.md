# Problems Identified

## LLM Processing
- No rate-limit enforcement before LLM calls
- Every long call gets full LLM analysis
- No token-aware scheduling
- RPM tracked instead of TPM
- LLM overload creates retry storms

## Queue & Retry Problems
- Single Celery queue for all customers
- No customer isolation
- Dual retry systems (Celery + Redis retry queue)
- Queue depth invisible
- Tasks can be duplicated

## Recording Pipeline
- Fixed 45-second wait
- Recording blocks LLM analysis
- Silent recording failures
- No retry poller
- No reconciliation process

## Reliability Problems
- Fire-and-forget asyncio tasks
- No durable workflow tracking
- No correlation IDs
- Downstream failures silently lost

## Circuit Breaker Problems
- Binary freeze behavior
- Global impact across customers
- Reactive instead of proactive capacity control
- No graceful degradation

# Proposed Improvements

- Durable interaction job tracking
- Token-aware rate limiter
- Customer quota isolation
- Priority-based scheduling
- Independent recording worker
- Exponential retry backoff
- Structured observability
- Natural backpressure instead of dialler freeze