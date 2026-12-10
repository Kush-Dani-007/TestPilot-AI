"""Custom exceptions and FastAPI exception handlers."""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base application error with HTTP status code."""

    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class MissingApiKeyError(AppError):
    """Raised when neither server nor client provides a Groq API key."""

    def __init__(self, message: str = "Groq API key is required. Set it in the UI or server environment.") -> None:
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED)


class GroqAuthError(AppError):
    """Raised when Groq rejects the provided API key."""

    def __init__(self, message: str = "Invalid Groq API key. Please check your key and try again.") -> None:
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED)


class GroqRateLimitError(AppError):
    """Raised when Groq rate limits the request."""

    def __init__(self, message: str = "Groq API rate limit exceeded. Please wait a moment and retry.") -> None:
        super().__init__(message=message, status_code=status.HTTP_429_TOO_MANY_REQUESTS)


class GroqTimeoutError(AppError):
    """Raised when the Groq API request times out."""

    def __init__(self, message: str = "Groq API request timed out. Please try again.") -> None:
        super().__init__(message=message, status_code=status.HTTP_504_GATEWAY_TIMEOUT)


class GroqServiceError(AppError):
    """Raised on Groq upstream network or response parsing failures."""

    def __init__(self, message: str = "Failed to generate test cases from Groq API.", status_code: int = status.HTTP_502_BAD_GATEWAY) -> None:
        super().__init__(message=message, status_code=status_code)


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI app."""

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "detail": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = exc.errors()
        first_msg = errors[0].get("msg", "Invalid request payload.") if errors else "Invalid request payload."
        # Strip Pydantic's 'Value error, ' prefix for cleaner user-facing messages
        if first_msg.startswith("Value error, "):
            first_msg = first_msg[len("Value error, "):]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"success": False, "detail": first_msg},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, _exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"success": False, "detail": "An unexpected internal server error occurred."},
        )
