from contextlib import asynccontextmanager

from fastapi import FastAPI
from rich.console import Console
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.v1 import auth, chat, health
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.middleware import logging_context_middleware

console = Console()


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    console.print("[bold green]tourist recommender starting[/bold green]")
    yield
    console.print("[bold yellow]tourist recommender stopping[/bold yellow]")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.state.limiter = chat.limiter
    app.add_exception_handler(RateLimitExceeded, lambda _, __: None)
    app.add_middleware(SlowAPIMiddleware)
    app.middleware("http")(logging_context_middleware)
    app.include_router(health.router)
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(chat.router, prefix=settings.api_prefix)
    return app


app = create_app()
