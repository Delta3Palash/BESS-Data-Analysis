"""Middleware for logging and metrics."""
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.utils.logging import log_api_call
from app.utils.metrics import record_request, active_requests


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all API requests."""

    async def dispatch(self, request: Request, call_next):
        """Process request and log details."""
        start_time = time.time()

        # Increment active requests
        active_requests.inc()

        try:
            response = await call_next(request)
            duration_ms = (time.time() - start_time) * 1000

            # Log the request
            log_api_call(
                endpoint=request.url.path,
                method=request.method,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )

            # Record metrics
            record_request(
                method=request.method,
                endpoint=request.url.path,
                status_code=response.status_code,
                duration=time.time() - start_time,
            )

            return response
        finally:
            # Decrement active requests
            active_requests.dec()


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware to collect performance metrics."""

    async def dispatch(self, request: Request, call_next):
        """Process request and collect metrics."""
        start_time = time.time()

        response = await call_next(request)

        # Record metrics
        duration = time.time() - start_time
        record_request(
            method=request.method,
            endpoint=request.url.path,
            status_code=response.status_code,
            duration=duration,
        )

        return response
