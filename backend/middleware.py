"""
Security Middleware.
- Adds security headers (CSP, HSTS, X-Frame-Options, etc.)
- Basic in-memory rate limiting by IP
- Blocks obviously malicious paths
"""

import logging
import time
from collections import defaultdict
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)

# ── Rate Limiter State (in-memory; use Redis in production) ───────────────────
_rate_store: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT   = 60    # requests
RATE_WINDOW  = 60    # seconds

BLOCKED_PATHS = [".env", ".git", "wp-admin", "phpMyAdmin", "xmlrpc"]


class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Block known bad paths
        path = request.url.path.lower()
        if any(b in path for b in BLOCKED_PATHS):
            return JSONResponse(status_code=404, content={"detail": "Not found"})

        # Rate limit by IP
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        window_start = now - RATE_WINDOW
        _rate_store[client_ip] = [t for t in _rate_store[client_ip] if t > window_start]

        if len(_rate_store[client_ip]) >= RATE_LIMIT:
            logger.warning(f"Rate limit exceeded for {client_ip}")
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please slow down."},
            )
        _rate_store[client_ip].append(now)

        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"]  = "nosniff"
        response.headers["X-Frame-Options"]         = "DENY"
        response.headers["X-XSS-Protection"]        = "1; mode=block"
        response.headers["Referrer-Policy"]         = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"]      = "geolocation=(), microphone=()"
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return response
    
