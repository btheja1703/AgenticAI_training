"""
MCP Server for Products Management System using FastMCP.

This module implements an MCP server with Streamable HTTP transport,
exposing product management tools and resources.
"""

import os
from typing import Optional
from dotenv import load_dotenv
from fastmcp import FastMCP
from products_management import Product, ProductUpdate, ProductsManager

# Load environment variables
load_dotenv()
DB_PATH = os.getenv('DATABASE_PATH', 'dbs/products.db')

# Initialize FastMCP server
mcp = FastMCP("products-management-server")

# Initialize ProductsManager
manager = ProductsManager(DB_PATH)


# MCP Resources - Sample Data
@mcp.resource("product://sample")
def get_sample_product() -> str:
    """Sample product data for demonstration."""
    return """
    {
        "product_id": "SAMPLE-001",
        "product_title": "Sample Electronic Product",
        "description": "A sample product for demonstration purposes",
        "units_in_stock": 100,
        "unit_price": 9999.99,
        "item_discount": 10.0,
        "warehouse_name": "Mumbai Central",
        "is_active": true
    }
    """


@mcp.resource("product://warehouses")
def get_warehouses_list() -> str:
    """List of available warehouses."""
    return """
    Available Warehouses:
    - Mumbai Central
    - Delhi NCR Hub
    - Bangalore Tech Park
    - Chennai Warehouse
    - Hyderabad Depot
    - Pune Distribution Center
    - Kolkata Storage
    - Ahmedabad Facility
    """


# MCP Prompts
@mcp.prompt("add-product")
def add_product_prompt() -> str:
    """Prompt template for adding a new product."""
    return """
    To add a new product, use the add_product tool with the following information:
    
    Required fields:
    - product_id: Unique identifier (e.g., "ELEC-051")
    - product_title: Product name
    - description: Product description
    - units_in_stock: Number of units available (>= 0)
    - unit_price: Price per unit (> 0)
    - warehouse_name: Warehouse location
    
    Optional fields:
    - item_discount: Discount percentage (0-100, default: 0)
    - is_active: Active status (default: true)
    
    Example:
    product_id: "ELEC-051"
    product_title: "New Smartphone"
    description: "Latest 5G smartphone with advanced features"
    units_in_stock: 50
    unit_price: 29999.99
    item_discount: 15.0
    warehouse_name: "Mumbai Central"
    is_active: true
    """


@mcp.prompt("search-products")
def search_products_prompt() -> str:
    """Prompt template for searching products."""
    return """
    To search for products, use the search_products tool with a search term.
    
    The search will look for matches in:
    - Product titles
    - Product descriptions
    
    Example search terms:
    - "smartphone" - finds all smartphones
    - "Samsung" - finds Samsung products
    - "gaming" - finds gaming-related products
    - "wireless" - finds wireless products
    """


# MCP Tools - Product Management

@mcp.tool()
def add_product(
    product_id: str,
    product_title: str,
    description: str,
    units_in_stock: int,
    unit_price: float,
    warehouse_name: str,
    item_discount: float = 0.0,
    is_active: bool = True
) -> str:
    """
    Add a new product to the inventory.
    
    Args:
        product_id: Unique product identifier (1-50 characters)
        product_title: Product name (1-200 characters)
        description: Product description (1-1000 characters)
        units_in_stock: Number of units in stock (must be >= 0)
        unit_price: Price per unit (must be > 0)
        warehouse_name: Warehouse location (1-100 characters)
        item_discount: Discount percentage (0-100, default: 0.0)
        is_active: Whether product is active (default: True)
        
    Returns:
        Success or error message
    """
    try:
        product = Product(
            product_id=product_id,
            product_title=product_title,
            description=description,
            units_in_stock=units_in_stock,
            unit_price=unit_price,
            item_discount=item_discount,
            warehouse_name=warehouse_name,
            is_active=is_active
        )
        manager.add_product(product)
        return f"✓ Successfully added product: {product_id} - {product_title}"
    except ValueError as e:
        return f"✗ Validation error: {str(e)}"
    except Exception as e:
        return f"✗ Error adding product: {str(e)}"


@mcp.tool()
def get_product(product_id: str) -> str:
    """
    Retrieve a product by its ID.
    
    Args:
        product_id: Product ID to retrieve
        
    Returns:
        Product information or error message
    """
    try:
        product = manager.get_product(product_id)
        if product is None:
            return f"✗ Product '{product_id}' not found"
        
        return f"""
Product Information:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ID: {product.product_id}
Title: {product.product_title}
Description: {product.description}
Stock: {product.units_in_stock} units
Price: ₹{product.unit_price:,.2f}
Discount: {product.item_discount}%
Warehouse: {product.warehouse_name}
Active: {'Yes' if product.is_active else 'No'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    except Exception as e:
        return f"✗ Error retrieving product: {str(e)}"


@mcp.tool()
def get_all_products(
    warehouse: Optional[str] = None,
    active_only: bool = False,
    min_stock: Optional[int] = None,
    max_price: Optional[float] = None,
    limit: Optional[int] = None
) -> str:
    """
    Get all products with optional filters.
    
    Args:
        warehouse: Filter by warehouse name (optional)
        active_only: Only return active products (default: False)
        min_stock: Minimum units in stock (optional)
        max_price: Maximum unit price (optional)
        limit: Maximum number of results (optional)
        
    Returns:
        List of products or error message
    """
    try:
        products = manager.list_products(
            warehouse=warehouse,
            active_only=active_only,
            min_stock=min_stock,
            max_price=max_price,
            limit=limit
        )
        
        if not products:
            return "No products found matching the criteria"
        
        result = f"Found {len(products)} product(s):\n\n"
        for product in products:
            result += f"• {product.product_id}: {product.product_title}\n"
            result += f"  Stock: {product.units_in_stock} | Price: ₹{product.unit_price:,.2f} | Warehouse: {product.warehouse_name}\n"
        
        return result
    except Exception as e:
        return f"✗ Error listing products: {str(e)}"


@mcp.tool()
def search_products(search_term: str) -> str:
    """
    Search products by title or description.
    
    Args:
        search_term: Search term to match in title or description
        
    Returns:
        List of matching products or error message
    """
    try:
        products = manager.search_products(search_term)
        
        if not products:
            return f"No products found matching '{search_term}'"
        
        result = f"Found {len(products)} product(s) matching '{search_term}':\n\n"
        for product in products:
            result += f"• {product.product_id}: {product.product_title}\n"
            result += f"  {product.description[:80]}...\n"
            result += f"  Stock: {product.units_in_stock} | Price: ₹{product.unit_price:,.2f}\n\n"
        
        return result
    except Exception as e:
        return f"✗ Error searching products: {str(e)}"


@mcp.tool()
def update_product(
    product_id: str,
    product_title: Optional[str] = None,
    description: Optional[str] = None,
    units_in_stock: Optional[int] = None,
    unit_price: Optional[float] = None,
    item_discount: Optional[float] = None,
    warehouse_name: Optional[str] = None,
    is_active: Optional[bool] = None
) -> str:
    """
    Update a product's information. Only provided fields will be updated.
    
    Args:
        product_id: Product ID to update
        product_title: New product title (optional)
        description: New description (optional)
        units_in_stock: New stock quantity (optional)
        unit_price: New unit price (optional)
        item_discount: New discount percentage (optional)
        warehouse_name: New warehouse name (optional)
        is_active: New active status (optional)
        
    Returns:
        Success or error message
    """
    try:
        updates = ProductUpdate(
            product_title=product_title,
            description=description,
            units_in_stock=units_in_stock,
            unit_price=unit_price,
            item_discount=item_discount,
            warehouse_name=warehouse_name,
            is_active=is_active
        )
        
        success = manager.update_product(product_id, updates)
        if not success:
            return f"✗ Product '{product_id}' not found"
        
        return f"✓ Successfully updated product: {product_id}"
    except Exception as e:
        return f"✗ Error updating product: {str(e)}"


@mcp.tool()
def delete_product(product_id: str) -> str:
    """
    Permanently delete a product from the inventory.
    
    Args:
        product_id: Product ID to delete
        
    Returns:
        Success or error message
    """
    try:
        success = manager.delete_product(product_id)
        if not success:
            return f"✗ Product '{product_id}' not found"
        
        return f"✓ Successfully deleted product: {product_id}"
    except Exception as e:
        return f"✗ Error deleting product: {str(e)}"


@mcp.tool()
def update_stock(product_id: str, quantity: int) -> str:
    """
    Update the stock quantity for a product.
    
    Args:
        product_id: Product ID
        quantity: New stock quantity (must be >= 0)
        
    Returns:
        Success or error message
    """
    try:
        if quantity < 0:
            return "✗ Stock quantity must be >= 0"
        
        success = manager.update_stock(product_id, quantity)
        if not success:
            return f"✗ Product '{product_id}' not found"
        
        return f"✓ Successfully updated stock for {product_id} to {quantity} units"
    except Exception as e:
        return f"✗ Error updating stock: {str(e)}"


@mcp.tool()
def activate_product(product_id: str) -> str:
    """
    Activate a product (make it active in inventory).
    
    Args:
        product_id: Product ID to activate
        
    Returns:
        Success or error message
    """
    try:
        success = manager.activate_product(product_id)
        if not success:
            return f"✗ Product '{product_id}' not found"
        
        return f"✓ Successfully activated product: {product_id}"
    except Exception as e:
        return f"✗ Error activating product: {str(e)}"


@mcp.tool()
def deactivate_product(product_id: str) -> str:
    """
    Deactivate a product (soft delete - keeps in database but marks as inactive).
    
    Args:
        product_id: Product ID to deactivate
        
    Returns:
        Success or error message
    """
    try:
        success = manager.deactivate_product(product_id)
        if not success:
            return f"✗ Product '{product_id}' not found"
        
        return f"✓ Successfully deactivated product: {product_id}"
    except Exception as e:
        return f"✗ Error deactivating product: {str(e)}"


@mcp.tool()
def get_warehouse_inventory(warehouse_name: str) -> str:
    """
    Get inventory statistics for a specific warehouse.
    
    Args:
        warehouse_name: Warehouse name
        
    Returns:
        Warehouse inventory statistics
    """
    try:
        stats = manager.get_warehouse_inventory(warehouse_name)
        
        return f"""
Warehouse Inventory Statistics:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Warehouse: {stats['warehouse_name']}
Total Products: {stats['total_products']}
Total Units: {stats['total_units']}
Total Value: ₹{stats['total_value']:,.2f}
Average Price: ₹{stats['avg_price']:,.2f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    except Exception as e:
        return f"✗ Error getting warehouse inventory: {str(e)}"


# Export MCP instance
__all__ = ["mcp"]
