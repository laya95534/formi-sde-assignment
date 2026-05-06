import logging
from typing import Any


logger = logging.getLogger("postcall")


def log_event(
    event_name: str,
    **kwargs: Any,
):
    logger.info(
        event_name,
        extra=kwargs,
    )

