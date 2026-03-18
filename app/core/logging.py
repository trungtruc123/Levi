import logging
import sys
from typing import Any

import structlog


def configure_logging() -> None:
    timestamper = structlog.processors.TimeStamper(fmt='iso')
    shared_processors: list[Any] = [
        structlog.stdlib.add_log_level,
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    logging.basicConfig(stream=sys.stdout, format='%(message)s', level=logging.INFO)
    structlog.configure(
        processors=[
            *shared_processors,
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(**context: Any) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger().bind(**context)
