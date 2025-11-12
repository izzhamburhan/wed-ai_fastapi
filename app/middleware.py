"""
Middleware for rate limiting and request validation.
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware using in-memory storage.
    For production, consider using Redis for distributed rate limiting.
    """
    
    def __init__(self, app):
        super().__init__(app)
        # Store: {(ip, endpoint): [(timestamp, count)]}
        self.request_counts: Dict[Tuple[str, str], list] = defaultdict(list)
        
        # Rate limit configurations: {endpoint_pattern: (max_requests, time_window_seconds)}
        self.rate_limits = {
            "/api/rsvp": (5, 3600),  # 5 requests per hour
            "/api/wishes": (3, 3600),  # 3 requests per hour
            "/api/ai/generate": (10, 3600),  # 10 requests per hour
            "/api/upload/background": (20, 86400),  # 20 requests per day
            "/api/upload/couple-image": (20, 86400),  # 20 requests per day
        }
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address from request."""
        # Check for X-Forwarded-For header (proxy/load balancer)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        # Check for X-Real-IP header
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to direct client IP
        return request.client.host if request.client else "unknown"
    
    def _clean_old_requests(self, requests: list, time_window: int) -> list:
        """Remove requests older than the time window."""
        cutoff_time = datetime.utcnow() - timedelta(seconds=time_window)
        return [req_time for req_time in requests if req_time > cutoff_time]
    
    def _is_rate_limited(self, ip: str, path: str) -> Tuple[bool, int, int]:
        """
        Check if the request should be rate limited.
        Returns: (is_limited, max_requests, time_window)
        """
        # Find matching rate limit configuration
        rate_limit_config = None
        for endpoint_pattern, config in self.rate_limits.items():
            if path.startswith(endpoint_pattern):
                rate_limit_config = config
                break
        
        if not rate_limit_config:
            return False, 0, 0
        
        max_requests, time_window = rate_limit_config
        key = (ip, path)
        
        # Clean old requests
        self.request_counts[key] = self._clean_old_requests(
            self.request_counts[key],
            time_window
        )
        
        # Check if limit exceeded
        current_count = len(self.request_counts[key])
        if current_count >= max_requests:
            return True, max_requests, time_window
        
        # Add current request
        self.request_counts[key].append(datetime.utcnow())
        return False, max_requests, time_window
    
    async def dispatch(self, request: Request, call_next):
        """Process the request and apply rate limiting."""
        # Skip rate limiting for GET requests and health checks
        if request.method == "GET" or request.url.path in ["/", "/health", "/docs", "/openapi.json"]:
            return await call_next(request)
        
        client_ip = self._get_client_ip(request)
        path = request.url.path
        
        is_limited, max_requests, time_window = self._is_rate_limited(client_ip, path)
        
        if is_limited:
            logger.warning(
                f"Rate limit exceeded for IP {client_ip} on {path}. "
                f"Limit: {max_requests} requests per {time_window} seconds"
            )
            
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Too many requests. Maximum {max_requests} requests allowed per {time_window // 3600} hour(s)",
                        "details": [
                            {
                                "message": f"Please wait before trying again",
                                "retry_after": time_window
                            }
                        ],
                        "timestamp": datetime.utcnow().isoformat()
                    }
                },
                headers={
                    "Retry-After": str(time_window)
                }
            )
        
        response = await call_next(request)
        return response


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """
    Middleware for additional request validation.
    Validates incoming requests and adds security headers.
    """
    
    # Maximum content length (10MB for file uploads)
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    
    async def dispatch(self, request: Request, call_next):
        """Process the request and validate."""
        # Add request ID for tracking
        request.state.request_id = f"{datetime.utcnow().timestamp()}-{id(request)}"
        
        # Validate content length for POST/PUT requests
        if request.method in ["POST", "PUT"]:
            content_length = request.headers.get("content-length")
            if content_length and int(content_length) > self.MAX_CONTENT_LENGTH:
                logger.warning(
                    f"Request payload too large: {content_length} bytes",
                    extra={"request_id": request.state.request_id}
                )
                return JSONResponse(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    content={
                        "error": {
                            "code": "PAYLOAD_TOO_LARGE",
                            "message": f"Request payload exceeds maximum size of {self.MAX_CONTENT_LENGTH} bytes",
                            "details": [{"message": "Please reduce the size of your request"}],
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    }
                )
        
        # Log incoming request
        logger.info(
            f"Incoming request: {request.method} {request.url.path}",
            extra={
                "request_id": request.state.request_id,
                "method": request.method,
                "path": request.url.path,
                "client_ip": request.client.host if request.client else "unknown"
            }
        )
        
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["X-Request-ID"] = request.state.request_id
        
        # Log response
        logger.info(
            f"Response: {response.status_code}",
            extra={
                "request_id": request.state.request_id,
                "status_code": response.status_code
            }
        )
        
        return response
