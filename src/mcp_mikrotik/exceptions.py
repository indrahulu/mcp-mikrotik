"""Custom exceptions for MikroTik client."""

from typing import Optional


class MikrotikError(Exception):
    """Base exception for MikroTik API errors."""
    
    def __init__(
        self, 
        message: str, 
        status_code: Optional[int] = None,
        response: Optional[str] = None
    ):
        """
        Initialize MikroTik error.
        
        Args:
            message: Error message
            status_code: HTTP status code if applicable
            response: Raw response text if available
        """
        self.status_code = status_code
        self.response = response
        super().__init__(message)
    
    def __str__(self) -> str:
        """Format error message with status code."""
        msg = super().__str__()
        if self.status_code:
            msg = f"[HTTP {self.status_code}] {msg}"
        return msg


class AuthenticationError(MikrotikError):
    """Raised when authentication fails."""
    pass


class NotFoundError(MikrotikError):
    """Raised when resource is not found."""
    pass


class RateLimitError(MikrotikError):
    """Raised when rate limit is exceeded."""
    pass


class ValidationError(MikrotikError):
    """Raised when input validation fails."""
    pass


class ConnectionError(MikrotikError):
    """Raised when connection to router fails."""
    pass


class TimeoutError(MikrotikError):
    """Raised when request times out."""
    pass
