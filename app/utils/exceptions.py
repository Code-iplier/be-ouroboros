"""Custom exception classes."""


class ApplicationError(Exception):
    """Base application error."""

    def __init__(self, message: str, code: str = "APP_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(self.message)


class ValidationError(ApplicationError):
    """Validation error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="VALIDATION_ERROR")


class NotFoundError(ApplicationError):
    """Resource not found error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="NOT_FOUND")


class DuplicateError(ApplicationError):
    """Duplicate resource error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="DUPLICATE")


class AuthenticationError(ApplicationError):
    """Authentication error."""

    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message, code="AUTH_ERROR")


class AuthorizationError(ApplicationError):
    """Authorization error."""

    def __init__(self, message: str = "Unauthorized access") -> None:
        super().__init__(message, code="AUTH_FORBIDDEN")


class DatabaseError(ApplicationError):
    """Database error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="DATABASE_ERROR")
