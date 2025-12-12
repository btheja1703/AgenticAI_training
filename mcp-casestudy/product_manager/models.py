"""
Data models for the product manager package.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, CheckConstraint
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class ProductSequence(Base):
    """SQLAlchemy model for product ID sequence."""
    __tablename__ = 'product_sequence'
    
    id = Column(Integer, primary_key=True, default=1)
    next_value = Column(Integer, nullable=False, default=1)
    
    __table_args__ = (
        CheckConstraint('id = 1', name='single_row_check'),
    )


class ProductModel(Base):
    """SQLAlchemy model for products table."""
    __tablename__ = 'products'
    
    product_id = Column(String, primary_key=True)
    title = Column(String, nullable=False, index=True)
    description = Column(String, nullable=False)
    units_in_stock = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    warehouse_name = Column(String, nullable=False, index=True)
    warehouse_location = Column(String, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        CheckConstraint('units_in_stock >= 0', name='check_stock_non_negative'),
        CheckConstraint('unit_price > 0', name='check_price_positive'),
    )
    
    def to_product(self) -> 'Product':
        """Convert ORM model to Product dataclass."""
        warehouse = Warehouse(
            name=self.warehouse_name,
            location=self.warehouse_location
        )
        return Product(
            product_id=self.product_id,
            title=self.title,
            description=self.description,
            units_in_stock=self.units_in_stock,
            unit_price=self.unit_price,
            warehouse=warehouse,
            is_active=self.is_active
        )


@dataclass
class Warehouse:
    """Represents warehouse information."""
    name: str
    location: str
    
    def __post_init__(self):
        """Validate warehouse data."""
        if not self.name or not self.name.strip():
            raise ValueError("Warehouse name cannot be empty")
        if not self.location or not self.location.strip():
            raise ValueError("Warehouse location cannot be empty")
    
    def to_dict(self) -> dict:
        """Convert warehouse to dictionary."""
        return {
            "name": self.name,
            "location": self.location
        }


@dataclass
class Product:
    """Represents a product in the e-commerce store."""
    product_id: str
    title: str
    description: str
    units_in_stock: int
    unit_price: float
    warehouse: Warehouse
    is_active: bool = True
    
    def __post_init__(self):
        """Validate product data."""
        if not self.title or not self.title.strip():
            raise ValueError("Product title cannot be empty")
        if not self.description or not self.description.strip():
            raise ValueError("Product description cannot be empty")
        if self.units_in_stock < 0:
            raise ValueError("Units in stock cannot be negative")
        if self.unit_price <= 0:
            raise ValueError("Unit price must be greater than zero")
        if not isinstance(self.warehouse, Warehouse):
            raise ValueError("Warehouse must be a Warehouse instance")
    
    def to_dict(self) -> dict:
        """Convert product to dictionary."""
        return {
            "product_id": self.product_id,
            "title": self.title,
            "description": self.description,
            "units_in_stock": self.units_in_stock,
            "unit_price": self.unit_price,
            "warehouse_name": self.warehouse.name,
            "warehouse_location": self.warehouse.location,
            "is_active": self.is_active
        }
    
    def to_model(self) -> ProductModel:
        """Convert Product dataclass to ORM model."""
        return ProductModel(
            product_id=self.product_id,
            title=self.title,
            description=self.description,
            units_in_stock=self.units_in_stock,
            unit_price=self.unit_price,
            warehouse_name=self.warehouse.name,
            warehouse_location=self.warehouse.location,
            is_active=self.is_active
        )
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Product':
        """Create a Product instance from a dictionary."""
        warehouse = Warehouse(
            name=data["warehouse_name"],
            location=data["warehouse_location"]
        )
        return cls(
            product_id=data["product_id"],
            title=data["title"],
            description=data["description"],
            units_in_stock=data["units_in_stock"],
            unit_price=data["unit_price"],
            warehouse=warehouse,
            is_active=data.get("is_active", True)
        )
