class AppError(Exception):
    """Base class for all application-specific exceptions."""


class NotFoundError(AppError):
    """Raised when a requested resource is not found."""

    def __init__(self, resource: str, key: str | int) -> None:
        super().__init__(f"{resource} with key '{key}' not found.")


class ConflictError(AppError):
    """Raised when a resource conflict occurs (e.g. duplicate entry)."""

    def __init__(self, resource: str, key: str | int) -> None:
        super().__init__(f"Conflict with {resource} and key '{key}' already exists.")


class LLMUnavailableError(AppError):
    """Raised when the LLM provider is unavailable."""


class UnauthorizedError(AppError):
    """Raised when a caller is not logged in or the token is invalid."""


class ForbiddenError(AppError):
    """Raised when a caller is logged in but lacks permission."""
