from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from rich.console import Console

from app.api.v1.health import router as health_router
from app.api.v1.travel import router as travel_router
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.core.metrics import REQUEST_COUNT


settings = get_settings()
console = Console()


@asynccontextmanager
async def lifespan(app: FastAPI):
    _ = app
    configure_logging()
    console.print('[bold cyan]travel planner api starting[/bold cyan]')
    yield
    console.print('[bold cyan]travel planner api stopping[/bold cyan]')


app = FastAPI(title=settings.app_name, lifespan=lifespan)
logger = get_logger(service='travel_planner_api')

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.middleware('http')
async def metrics_logging_middleware(request: Request, call_next):
    request_id = str(uuid4())
    logger_with_context = logger.bind(request_id=request_id, path=request.url.path)
    try:
        response = await call_next(request)
    except Exception:
        logger_with_context.exception('request_failed')
        REQUEST_COUNT.labels(path=request.url.path, method=request.method, status='500').inc()
        raise

    REQUEST_COUNT.labels(path=request.url.path, method=request.method, status=str(response.status_code)).inc()
    logger_with_context.info('request_completed', status_code=response.status_code)
    return response


@app.get('/metrics')
async def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(travel_router, prefix=settings.api_prefix)
