# Error Handling and Validation Implementation

## Overview

This document describes the error handling and validation implementation for the Wedding Card Generator API backend.

## Implemented Features

### 1. Global Exception Handlers (Task 5.1)

**File:** `backend/app/exceptions.py`

Implemented standardized error response format and global exception handlers for:

- **RequestValidationError**: Handles Pydantic validation errors from request payloads
- **ValidationError**: Handles Pydantic model validation errors
- **SQLAlchemyError**: Handles database-related errors
- **Generic Exception**: Catches all unhandled exceptions

**Error Response Format:**
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": [
      {
        "field": "field_name",
        "message": "Specific error message",
        "type": "error_type"
      }
    ],
    "timestamp": "ISO8601 datetime"
  }
}
```

**Features:**
- Standardized error format across all endpoints
- Detailed field-level validation errors
- Contextual logging with request information
- Sanitized error messages (no sensitive data exposed)

### 2. Rate Limiting Middleware (Task 5.2)

**File:** `backend/app/middleware.py` - `RateLimitMiddleware`

Implemented in-memory rate limiting with the following limits:

| Endpoint | Limit | Time Window |
|----------|-------|-------------|
| `/api/rsvp` | 5 requests | 1 hour |
| `/api/wishes` | 3 requests | 1 hour |
| `/api/ai/generate` | 10 requests | 1 hour |
| `/api/upload/background` | 20 requests | 1 day |
| `/api/upload/couple-image` | 20 requests | 1 day |

**Features:**
- IP-based rate limiting
- Support for X-Forwarded-For and X-Real-IP headers (proxy/load balancer support)
- Automatic cleanup of old request records
- Returns 429 status code with Retry-After header
- Detailed error messages indicating limits and time windows

**Note:** For production deployment with multiple servers, consider using Redis for distributed rate limiting.

### 3. Request Validation Middleware (Task 5.3)

**File:** `backend/app/middleware.py` - `RequestValidationMiddleware`

Implemented comprehensive request validation and security features:

**Validation:**
- Content-length validation (max 10MB for file uploads)
- Returns 413 status code for oversized payloads

**Security Headers:**
- `X-Content-Type-Options: nosniff` - Prevents MIME type sniffing
- `X-Frame-Options: DENY` - Prevents clickjacking attacks
- `X-XSS-Protection: 1; mode=block` - Enables XSS protection
- `X-Request-ID` - Unique request identifier for tracking

**Logging:**
- Logs all incoming requests with method, path, and client IP
- Logs all responses with status code
- Includes request ID for correlation

**CORS Configuration:**
Already configured in `main.py` with:
- Configurable allowed origins from settings
- Credentials support
- All methods and headers allowed

## Integration

All exception handlers and middleware are registered in `backend/app/main.py`:

```python
# Register exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(ValidationError, pydantic_validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Add middleware (order matters - first added is outermost)
app.add_middleware(RequestValidationMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(CORSMiddleware, ...)
```

## Testing

A comprehensive test suite has been created in `backend/test_error_handling_manual.py` that verifies:

1. ✅ Validation error response format
2. ✅ Security headers presence
3. ✅ 404 error handling
4. ✅ Rate limiting functionality
5. ✅ CORS configuration

**Test Results:**
All tests pass successfully, confirming:
- Standardized error responses
- Proper security headers on all responses
- Rate limiting triggers after configured limits
- CORS headers are properly set

## Requirements Satisfied

- **Requirement 12.6**: Global exception handlers with standardized error format and logging
- **Requirement 5.1**: Rate limiting for RSVP submissions (5 per IP per hour)
- **Requirement 5.5**: Rate limiting for wish submissions (3 per IP per hour)
- **Requirement 12.7**: CORS configuration for frontend domain
- **Requirement 12.8**: Request payload validation against schemas

## Future Enhancements

For production deployment, consider:

1. **Distributed Rate Limiting**: Implement Redis-based rate limiting for multi-server deployments
2. **Advanced Monitoring**: Integrate with services like Sentry for error tracking
3. **API Key Authentication**: Add API key validation for additional security
4. **Request Throttling**: Implement more sophisticated throttling strategies
5. **Geo-blocking**: Add IP-based geo-blocking if needed
6. **DDoS Protection**: Integrate with services like Cloudflare for DDoS protection

## Configuration

Rate limits and other settings can be adjusted in `backend/app/middleware.py`:

```python
self.rate_limits = {
    "/api/rsvp": (5, 3600),  # (max_requests, time_window_seconds)
    "/api/wishes": (3, 3600),
    "/api/ai/generate": (10, 3600),
    "/api/upload/background": (20, 86400),
    "/api/upload/couple-image": (20, 86400),
}
```

CORS origins are configured in `backend/app/config.py`:

```python
CORS_ORIGINS: List[str] = ["http://localhost:3000"]
```
