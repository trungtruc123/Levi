import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import Request, Response

from app.core.logging import get_logger
from app.core.metrics import REQUEST_COUNT, REQUEST_LATENCY

logger = get_logger(__name__)


async def logging_context_middleware(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
    request.state.request_id = request_id
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_failed", request_id=request_id, path=request.url.path)
        raise

    elapsed = time.perf_counter() - start
    REQUEST_LATENCY.labels(request.method, request.url.path).observe(elapsed)
    REQUEST_COUNT.labels(request.method, request.url.path, response.status_code).inc()
    response.headers["x-request-id"] = request_id
    logger.info("request_completed", request_id=request_id, path=request.url.path, latency=elapsed)
    return response
