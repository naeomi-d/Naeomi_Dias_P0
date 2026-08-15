class OrderValidationError(ValueError):
    """Base exception for order processing and order lifecycle errors."""


class OrderNotFoundError(OrderValidationError):
    """Raised when the specified order does not exist or does not belong to the user."""


class InvalidOrderStatusError(OrderValidationError):
    """Raised when an action (such as cancellation) is attempted on an incompatible order status."""
