"""
Custom exceptions for the product manager package.
"""


class ProductManagerError(Exception):
    """Base exception for all product manager errors."""
    pass


class ProductNotFoundError(ProductManagerError):
    """Raised when a product is not found."""
    pass


class ValidationError(ProductManagerError):
    """Raised when input validation fails."""
    pass


class DatabaseError(ProductManagerError):
    """Raised when database operations fail."""
    pass
