"""Custom exceptions for the project."""


class RestaurantAgentError(Exception):
    """Base exception for all restaurant agent errors."""


class NoRestaurantFoundError(RestaurantAgentError):
    """Raised when no restaurant can be selected from the dataset."""
