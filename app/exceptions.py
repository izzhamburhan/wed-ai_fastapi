"""
Custom exceptions and error handlers for the Wedding Card Generator API.
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ErrorResponse:
    """Standardized error response format."""
    
    @staticmethod
    def create(
        code: str,
        message: str,
        details: list = None,
        status_code: int = 500
    ) -> dict:
        """Create a standardized error response."""
        return {
            "error": {
                "code": code,
                "message": message,
                "details": details or [],
                "timestamp": datetime.utcnow().isoformat()
            }
        }


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle Pydantic validation errors.
    Returns 400 Bad Request with detailed field errors.
    """
    logger.warning(f"Validation error on {request.url.path}: {exc.errors()}")
    
    details = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        details.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse.create(
            code="VALIDATION_ERROR",
            message="Invalid input data",
            details=details,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    )


async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    """
    Handle Pydantic ValidationError.
    Returns 400 Bad Request with detailed field errors.
    """
    logger.warning(f"Pydantic validation error on {request.url.path}: {exc.errors()}")
    
    details = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        details.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse.create(
            code="VALIDATION_ERROR",
            message="Invalid input data",
            details=details,
            status_code=status.HTTP_400_BAD_REQUEST
        )
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """
    Handle SQLAlchemy database errors.
    Returns 500 Internal Server Error.
    """
    logger.error(f"Database error on {request.url.path}: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse.create(
            code="DATABASE_ERROR",
            message="A database error occurred",
            details=[{"message": "Please try again later"}],
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """
    Handle all unhandled exceptions.
    Returns 500 Internal Server Error.
    """
    logger.error(
        f"Unhandled exception on {request.url.path}: {str(exc)}",
        exc_info=True,
        extra={
            "method": request.method,
            "url": str(request.url),
            "client": request.client.host if request.client else None
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse.create(
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected error occurred",
            details=[{"message": "Please try again later"}],
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    )
