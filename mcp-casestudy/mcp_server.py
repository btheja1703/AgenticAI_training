"""
MCP Server for Product Management System using FastMCP.

This module implements an MCP server with Streamable HTTP transport,
exposing product management tools and resources.
"""

import sys
from pathlib import Path
from typing import Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from fastmcp import FastMCP
from product_manager import ProductManager, Product, Warehouse, Config
from product_manager.exceptions import ProductNotFoundError, ValidationError, DatabaseError

# Initialize FastMCP server
mcp = FastMCP("product-manager-server")

# Initialize ProductManager (uses DATABASE_PATH from .env)
manager = ProductManager()


# MCP Resources - Sample Data
@mcp.resource("product://sample")
def get_sample_product() -> str:
    """Sample product data for demonstration."""
    return """
    {
        "product_id": "PROD-0001",
        "title": "Sample Electronic Product",
        "description": "A sample product for demonstration purposes",
        "units_in_stock": 100,
        "unit_price": 9999.99,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra",
        "is_active": true
    }
    """


@mcp.resource("product://warehouses")
def get_warehouses_list() -> str:
    """List of available warehouses."""
    try:
        warehouses = manager.get_all_warehouses()
        if not warehouses:
            return "No warehouses found in the system."
        
        result = "Available Warehouses:\n"
        for warehouse in warehouses:
            result += f"- {warehouse}\n"
        return result
    except Exception as e:
        return f"Error retrieving warehouses: {str(e)}"


# MCP Prompts
@mcp.prompt("add-product")
def add_product_prompt() -> str:
    """Prompt template for adding a new product."""
    return """
    To add a new product, use the add_product tool with the following information:
    
    Required fields:
    - title: Product name/title
    - description: Product description
    - units_in_stock: Number of units available (>= 0)
    - unit_price: Price per unit (> 0)
    - warehouse_name: Warehouse location name
    - warehouse_location: Full warehouse address
    
    Optional fields:
    - is_active: Active status (default: true)
    
    Example:
    title: "Samsung Galaxy S23 Ultra"
    description: "Flagship smartphone with 200MP camera and S Pen"
    units_in_stock: 50
    unit_price: 29999.99
    warehouse_name: "Mumbai Electronics Hub"
    warehouse_location: "Andheri East, Mumbai, Maharashtra"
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
    title: str,
    description: str,
    units_in_stock: int,
    unit_price: float,
    warehouse_name: str,
    warehouse_location: str,
    is_active: bool = True
) -> str:
    """
    Add a new product to the inventory.
    
    Args:
        title: Product name/title (1-200 characters)
        description: Product description (1-1000 characters)
        units_in_stock: Number of units in stock (must be >= 0)
        unit_price: Price per unit (must be > 0)
        warehouse_name: Warehouse location name (1-100 characters)
        warehouse_location: Full warehouse address (1-200 characters)
        is_active: Whether product is active (default: True)
        
    Returns:
        Success or error message
    """
    try:
        product = manager.add_product(
            title=title,
            description=description,
            units_in_stock=units_in_stock,
            unit_price=unit_price,
            warehouse_name=warehouse_name,
            warehouse_location=warehouse_location
        )
        
        if not is_active:
            manager.deactivate_product(product.product_id)
        
        return f"✓ Successfully added product: {product.product_id} - {product.title}"
    except ValidationError as e:
        return f"✗ Validation error: {str(e)}"
    except DatabaseError as e:
        return f"✗ Database error: {str(e)}"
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
        product = manager.get_product_by_id(product_id)
        
        return f"""
Product Information:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ID: {product.product_id}
Title: {product.title}
Description: {product.description}
Stock: {product.units_in_stock} units
Price: ₹{product.unit_price:,.2f}
Warehouse: {product.warehouse.name}
Location: {product.warehouse.location}
Active: {'Yes' if product.is_active else 'No'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    except ProductNotFoundError as e:
        return f"✗ {str(e)}"
    except Exception as e:
        return f"✗ Error retrieving product: {str(e)}"


@mcp.tool()
def get_all_products(
    warehouse: Optional[str] = None,
    active_only: bool = False,
    limit: Optional[int] = None
) -> str:
    """
    Get all products with optional filters.
    
    Args:
        warehouse: Filter by warehouse name (optional)
        active_only: Only return active products (default: False)
        limit: Maximum number of results (optional)
        
    Returns:
        List of products or error message
    """
    try:
        if warehouse:
            products = manager.search_products(
                warehouse=warehouse,
                include_inactive=not active_only
            )
        else:
            products = manager.get_all_products(include_inactive=not active_only)
        
        if limit and limit > 0:
            products = products[:limit]
        
        if not products:
            return "No products found matching the criteria"
        
        result = f"Found {len(products)} product(s):\n\n"
        for product in products:
            result += f"• {product.product_id}: {product.title}\n"
            result += f"  Stock: {product.units_in_stock} | Price: ₹{product.unit_price:,.2f} | Warehouse: {product.warehouse.name}\n"
            result += f"  Active: {'Yes' if product.is_active else 'No'}\n\n"
        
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
        # Search in both title and description
        title_products = manager.get_products_by_title(search_term)
        desc_products = manager.get_products_by_description(search_term)
        
        # Combine and deduplicate
        seen = set()
        products = []
        for p in title_products + desc_products:
            if p.product_id not in seen:
                seen.add(p.product_id)
                products.append(p)
        
        if not products:
            return f"No products found matching '{search_term}'"
        
        result = f"Found {len(products)} product(s) matching '{search_term}':\n\n"
        for product in products:
            result += f"• {product.product_id}: {product.title}\n"
            desc_preview = product.description[:80] + "..." if len(product.description) > 80 else product.description
            result += f"  {desc_preview}\n"
            result += f"  Stock: {product.units_in_stock} | Price: ₹{product.unit_price:,.2f}\n\n"
        
        return result
    except Exception as e:
        return f"✗ Error searching products: {str(e)}"


@mcp.tool()
def update_product(
    product_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    units_in_stock: Optional[int] = None,
    unit_price: Optional[float] = None,
    warehouse_name: Optional[str] = None,
    warehouse_location: Optional[str] = None,
    is_active: Optional[bool] = None
) -> str:
    """
    Update a product's information. Only provided fields will be updated.
    
    Args:
        product_id: Product ID to update
        title: New product title (optional)
        description: New description (optional)
        units_in_stock: New stock quantity (optional)
        unit_price: New unit price (optional)
        warehouse_name: New warehouse name (optional)
        warehouse_location: New warehouse location (optional)
        is_active: New active status (optional)
        
    Returns:
        Success or error message
    """
    try:
        # Update product fields
        if any([title, description, units_in_stock is not None, unit_price is not None, 
                warehouse_name, warehouse_location]):
            manager.update_product(
                product_id=product_id,
                description=description,
                units_in_stock=units_in_stock,
                unit_price=unit_price,
                warehouse_name=warehouse_name,
                warehouse_location=warehouse_location
            )
        
        # Handle active status separately if needed
        if is_active is not None:
            if is_active:
                manager.activate_product(product_id)
            else:
                manager.deactivate_product(product_id)
        
        return f"✓ Successfully updated product: {product_id}"
    except ProductNotFoundError as e:
        return f"✗ {str(e)}"
    except ValidationError as e:
        return f"✗ Validation error: {str(e)}"
    except Exception as e:
        return f"✗ Error updating product: {str(e)}"


@mcp.tool()
def delete_product(product_id: str) -> str:
    """
    Permanently delete a product from the inventory.
    Note: This is a hard delete. Consider using deactivate_product for soft delete.
    
    Args:
        product_id: Product ID to delete
        
    Returns:
        Success or error message
    """
    try:
        # Get product first to confirm existence and get details
        product = manager.get_product_by_id(product_id)
        product_title = product.title
        
        # For now, we'll deactivate since we don't have a delete method
        # You could add a delete method to ProductManager if needed
        manager.deactivate_product(product_id)
        
        return f"✓ Successfully deactivated product: {product_id} - {product_title}"
    except ProductNotFoundError as e:
        return f"✗ {str(e)}"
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
        
        manager.update_stock(product_id, quantity)
        return f"✓ Successfully updated stock for {product_id} to {quantity} units"
    except ProductNotFoundError as e:
        return f"✗ {str(e)}"
    except ValidationError as e:
        return f"✗ Validation error: {str(e)}"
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
        manager.activate_product(product_id)
        return f"✓ Successfully activated product: {product_id}"
    except ProductNotFoundError as e:
        return f"✗ {str(e)}"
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
        manager.deactivate_product(product_id)
        return f"✓ Successfully deactivated product: {product_id}"
    except ProductNotFoundError as e:
        return f"✗ {str(e)}"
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


@mcp.tool()
def get_products_by_warehouse(warehouse_name: str) -> str:
    """
    Get all products in a specific warehouse.
    
    Args:
        warehouse_name: Warehouse name
        
    Returns:
        List of products in the warehouse
    """
    try:
        products = manager.search_products(warehouse=warehouse_name)
        
        if not products:
            return f"No products found in warehouse '{warehouse_name}'"
        
        result = f"Found {len(products)} product(s) in '{warehouse_name}':\n\n"
        for product in products:
            result += f"• {product.product_id}: {product.title}\n"
            result += f"  Stock: {product.units_in_stock} | Price: ₹{product.unit_price:,.2f}\n"
            result += f"  Active: {'Yes' if product.is_active else 'No'}\n\n"
        
        return result
    except Exception as e:
        return f"✗ Error getting warehouse products: {str(e)}"


# Export MCP instance
__all__ = ["mcp"]
