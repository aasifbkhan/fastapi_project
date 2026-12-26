"""
Devflow intitalization module
"""
from urllib.parse import urlparse

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from api.router import api_router
from core.config import settings
from core.rate_limit import limiter
from middleware.auth import AuthJWTMiddleware


def cors_origins_for(frontend_url: str) -> list[str]:
    """Allow FRONTEND_URL and its localhost / 127.0.0.1 twin for local Angular."""
    normalized = frontend_url.rstrip("/")
    origins = {normalized}
    parsed = urlparse(normalized)
    if parsed.hostname in {"localhost", "127.0.0.1"}:
        twin_host = "127.0.0.1" if parsed.hostname == "localhost" else "localhost"
        netloc = f"{twin_host}:{parsed.port}" if parsed.port else twin_host
        origins.add(parsed._replace(netloc=netloc).geturl().rstrip("/"))
    return sorted(origins)


app = FastAPI(
    title="DevFlow",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(AuthJWTMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins_for(settings.FRONTEND_URL),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Accept",
        "Authorization",
        "Content-Type",
        "Origin",
        "X-Requested-With",
    ],
)

app.include_router(api_router, prefix="/api")
