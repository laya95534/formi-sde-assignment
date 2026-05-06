# Post-Call Processing Redesign

## Architecture Overview

The current system immediately dispatches completed interactions to LLM processing without enforcing provider rate limits. At high campaign scale this causes retry storms, queue buildup, delayed processing, and unreliable downstream workflows.

The redesigned architecture introduces:
- durable interaction jobs
- token-aware scheduling
- customer-level quota isolation
- priority-based execution
- independent recording processing
- structured observability

## Proposed Architecture

Webhook
    ↓
Persist Interaction Job
    ↓
Priority Scheduler
    ↓
Capacity Manager
    ↓
LLM Workers
    ↓
Downstream Jobs

## Key Improvements

### 1. Durable Job Tracking
All interactions are persisted with explicit job states:
- PENDING
- SCHEDULED
- PROCESSING
- COMPLETED
- FAILED
- DEAD_LETTER

### 2. Token-Aware Rate Limiting
A token bucket limiter enforces:
- requests per minute
- tokens per minute

before dispatching LLM requests.

### 3. Customer Isolation
Each customer receives reserved token capacity to prevent noisy-neighbor issues.

### 4. Priority Scheduling
High-value calls:
- confirmed bookings
- callback requests
- interested leads

are prioritized over:
- spam
- voicemail
- short calls

### 5. Recording Retry Poller
Recording retrieval uses exponential retry backoff instead of fixed sleep delays.

### 6. Structured Observability
Structured logs and metrics provide:
- queue visibility
- retry visibility
- token usage tracking
- correlation IDs
- processing latency

## Tradeoffs

- Postgres durable jobs preferred over Kafka for implementation simplicity
- Deferred scheduling preferred over aggressive retries
- Approximate token estimation preferred over expensive tokenizer execution
- Recording uploads treated as eventually consistent workflows

## Assumptions

- Not all calls require immediate processing
- CRM updates are eventually consistent
- Short transcripts do not require full LLM analysis
- Token estimates within ±15% are acceptable