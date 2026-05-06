from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


class JobStatus(str, Enum):
    PENDING = "PENDING"
    SCHEDULED = "SCHEDULED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    DEAD_LETTER = "DEAD_LETTER"


@dataclass
class InteractionJob:
    interaction_id: str
    customer_id: str
    estimated_tokens: int
    priority: str

    status: JobStatus = JobStatus.PENDING

    retry_count: int = 0

    created_at: datetime = datetime.utcnow()

    scheduled_at: Optional[datetime] = None