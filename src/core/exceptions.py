"""
Custom exception hierarchy for error categorization.
Transient errors are temporary and can be retried.
Permanent errors won't benefit from retries.
"""

class ResilienceError(Exception):
    """Base exception for all resilience framework errors."""
    pass

class TransientError(ResilienceError):
    """
    Temporary failures that might recover on retry.
    Examples: timeouts, 503 Service Unavailable, network issues
    """
    def __init__(self, message: str, original_error: Exception = None):
        super().__init__(message)
        self.original_error = original_error

class PermanentError(ResilienceError):
    """
    Permanent failures that won't recover with retries.
    Examples: 401 Unauthorized, invalid payloads, quota exceeded
    """
    def __init__(self, message: str, original_error: Exception = None):
        super().__init__(message)
        self.original_error = original_error

class ServiceTimeoutError(TransientError):
    """Service request timed out."""
    pass

class ServiceUnavailableError(TransientError):
    """Service returns 503/504 or is temporarily unavailable."""
    pass

class NetworkError(TransientError):
    """Network connectivity issues."""
    pass

class RateLimitError(TransientError):
    """Rate limit exceeded but will reset after some time."""
    pass

class AuthenticationError(PermanentError):
    """Invalid credentials (401/403)."""
    pass

class QuotaExceededError(PermanentError):
    """API quota exceeded."""
    pass

class ValidationError(PermanentError):
    """Invalid request payload or parameters."""
    pass

class ConfigurationError(PermanentError):
    """Invalid configuration."""
    pass
