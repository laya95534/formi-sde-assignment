from enum import Enum


class JobPriority(str, Enum):
    HIGH = "HIGH"
    NORMAL = "NORMAL"
    LOW = "LOW"


def classify_priority(transcript: str) -> JobPriority:
    transcript = transcript.lower()

    high_priority_keywords = [
        "schedule",
        "callback",
        "interested",
        "booked",
        "demo",
    ]

    low_priority_keywords = [
        "wrong number",
        "voicemail",
        "spam",
        "not interested",
    ]

    for keyword in high_priority_keywords:
        if keyword in transcript:
            return JobPriority.HIGH

    for keyword in low_priority_keywords:
        if keyword in transcript:
            return JobPriority.LOW

    return JobPriority.NORMAL