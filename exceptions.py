class SlideDeckError(Exception):
    """Base exception for this application."""


class ConfigurationError(SlideDeckError):
    """Invalid CLI arguments or missing API key."""


class GenerationError(SlideDeckError):
    """Claude API call failed or returned unexpected content."""

    def __init__(self, message: str, cause: Exception | None = None):
        super().__init__(message)
        self.__cause__ = cause


class RenderError(SlideDeckError):
    """python-pptx rendering failed."""
