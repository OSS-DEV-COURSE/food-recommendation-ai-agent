"""Custom exceptions for the project."""


class RestaurantAgentError(Exception):
    """Base exception for all restaurant agent errors."""


class MissingConditionError(RestaurantAgentError):
    """Raised when a user request is missing required search conditions."""


class LocationNotFoundError(RestaurantAgentError):
    """Raised when the requested location does not exist in the dataset."""


class NoSearchResultError(RestaurantAgentError):
    """Raised when no restaurant matches the given search conditions."""


class AmbiguousCategoryError(RestaurantAgentError):
    """Raised when the requested food category is too vague to resolve."""


class ExternalApiError(RestaurantAgentError):
    """Raised when an external API call fails in future integrations."""
