import logging
import uuid
from contextlib import contextmanager
from typing import Iterator

logger = logging.getLogger("traceguard.telemetry")


@contextmanager
def trace_span(name: str, metadata: dict | None = None) -> Iterator[str]:
    """
    Wraps Future AGI tracing spans. Replace the inner hook with the exact
    Future AGI SDK tracer from spaces.geekroom.co.in participant guide.
    """
    span_id = str(uuid.uuid4())[:8]
    logger.info("span_start name=%s span_id=%s meta=%s", name, span_id, metadata or {})
    try:
        yield span_id
    finally:
        logger.info("span_end name=%s span_id=%s", name, span_id)
