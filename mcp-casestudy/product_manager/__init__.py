"""
Product Manager Package
A Python module for managing products in an e-commerce electronic store.
"""

from .product_manager import ProductManager
from .models import Product, Warehouse
from .config import Config
from .exceptions import (
    ProductManagerError,
    ProductNotFoundError,
    ValidationError,
    DatabaseError
)

__version__ = "1.0.0"
__all__ = [
    "ProductManager",
    "Product",
    "Warehouse",
    "Config",
    "ProductManagerError",
    "ProductNotFoundError",
    "ValidationError",
    "DatabaseError"
]
