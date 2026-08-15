class CartValidationError(ValueError):
    """Base exception for shopping cart validation and business rule errors."""


class InsufficientStockError(CartValidationError):
    """Raised when the requested product quantity exceeds available stock."""


class EmptyCartError(CartValidationError):
    """Raised when an operation requires items in the cart but the cart is empty."""
