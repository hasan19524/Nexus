class AIProviderError(Exception):
    """Base exception for AI provider errors."""

    pass


class AuthenticationError(AIProviderError):
    """Raised when API key is invalid or missing."""

    pass


class RateLimitError(AIProviderError):
    """Raised when the provider rate limits requests."""

    pass


class ProviderUnavailableError(AIProviderError):
    """Raised when the provider service is down or unreachable."""

    pass


class InvalidModelError(AIProviderError):
    """Raised when the specified model does not exist."""

    pass
