"""
Recording pipeline — fetches the call recording from Exotel and uploads to S3.

How Exotel works:
  After a call ends, Exotel processes the audio and makes a recording URL
  available via their REST API. The time between call-end and URL availability
  varies: typically 10–30 seconds, but can be 60–90s under load on their end.

  The URL is fetched via:
      GET /v1/Accounts/{account_sid}/Calls/{call_sid}/Recording
  Returns 200 + recording_url if ready, 404 if not yet available.

Current approach:
  Wait 45 seconds. Try once. If it's not there, give up silently.

This means:
  - Recordings ready in 10s: we waste 35 seconds of wall time
  - Recordings ready in 60s: we miss them entirely, no retry, no alert
  - We have no idea how many recordings we're silently missing

The Exotel API is poll-friendly — they don't rate-limit the status endpoint.
The information needed to fix this is already available: try, check, sleep
a bit, try again. How many times and with what interval is worth thinking about.

Note: recording upload and LLM analysis are completely independent. The LLM
reads the transcript text, not the audio. There's no reason they have to run
sequentially. What would need to change for them to run in parallel?
"""

import asyncio
import logging
from typing import Optional

import httpx

from src.config import settings

logger = logging.getLogger(__name__)


async def fetch_and_upload_recording(
    interaction_id: str,
    call_sid: str,
    exotel_account_id: str,
) -> Optional[str]:

    retry_delays = [10, 20, 40, 80]

    try:
        for attempt, delay in enumerate(retry_delays, start=1):

            recording_url = await _fetch_exotel_recording_url(
                call_sid,
                exotel_account_id,
            )

            if recording_url:
                logger.info(
                    "recording_available",
                    extra={
                        "interaction_id": interaction_id,
                        "attempt": attempt,
                    },
                )

                return await _upload_to_s3(
                    recording_url,
                    interaction_id,
                )

            logger.warning(
                "recording_not_ready_retrying",
                extra={
                    "interaction_id": interaction_id,
                    "attempt": attempt,
                    "next_retry_seconds": delay,
                },
            )

            await asyncio.sleep(delay)

        logger.error(
            "recording_unavailable_after_retries",
            extra={
                "interaction_id": interaction_id,
            },
        )

        return None

    except Exception as e:
        logger.exception(
            "recording_upload_error",
            extra={
                "interaction_id": interaction_id,
                "error": str(e),
            },
        )

        return None