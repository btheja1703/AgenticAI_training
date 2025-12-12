# Product Manager Package

A Python module for managing products in an e-commerce electronic store with SQLite database backend using SQLAlchemy ORM.

## Features

- **Product Management**: Add, update, activate/deactivate products
- **Sequential Product IDs**: Auto-generated IDs in format PROD-0001, PROD-0002, etc.
- **Warehouse Tracking**: Track which warehouse holds each product
- **Search Functionality**: Search by title, description, or warehouse (case-insensitive, partial match)
- **Input Validation**: Automatic validation of all inputs
- **Error Handling**: Custom exceptions for clear error reporting
- **Logging**: Comprehensive logging support
- **SQLAlchemy ORM**: Clean, maintainable database operations using SQLAlchemy

## Requirements

- Python 3.12+
- SQLAlchemy 2.0+
- python-dotenv 1.0+

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install sqlalchemy>=2.0.0 python-dotenv>=1.0.0
```

## Configuration

The package uses environment variables for configuration. Copy `.env.example` to `.env` and modify as needed:

```bash
cp .env.example .env
```

Configuration options in `.env`:

```env
# Database Configuration
DATABASE_PATH=db/electronic_products.db

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/product_manager.log

# MCP Server Configuration
MCP_SERVER_HOST=0.0.0.0
MCP_SERVER_PORT=8000
LOAD_SAMPLE_DATA=false
```

The database will be automatically created in the `db/` directory. The directory will be created if it doesn't exist.

Log files will be stored in the `logs/` directory, which will also be created automatically if needed.

## Quick Start

```python
from product_manager import ProductManager

# Initialize the manager (uses DATABASE_PATH from .env)
pm = ProductManager()

# Or specify a custom database path
pm = ProductManager("custom_products.db")

# Add a product
product = pm.add_product(
    title="Samsung Galaxy S23 Ultra",
    description="Flagship smartphone with 200MP camera",
    units_in_stock=50,
    unit_price=1199.99,
    warehouse_name="West Coast DC",
    warehouse_location="Los Angeles, CA"
)

# Update product
pm.update_product(
    product_id="PROD-0001",
    units_in_stock=45,
    unit_price=1149.99
)

# Search products
products = pm.search_products(title="Samsung")

# Get all products
all_products = pm.get_all_products()

# Deactivate/activate
pm.deactivate_product("PROD-0001")
pm.activate_product("PROD-0001")
```

## API Reference

### ProductManager

#### `__init__(db_path: str = None)`
Initialize the ProductManager with a database path. If not provided, uses `DATABASE_PATH` from `.env` file.

#### `add_product(...) -> Product`
Add a new product to the database.

**Parameters:**
- `title` (str): Product title
- `description` (str): Product description
- `units_in_stock` (int): Number of units available (≥ 0)
- `unit_price` (float): Price per unit (> 0)
- `warehouse_name` (str): Name of the warehouse
- `warehouse_location` (str): Location of the warehouse

**Returns:** Created Product object

**Raises:** 
- `ValidationError`: Invalid input
- `DatabaseError`: Database operation failed

#### `update_product(product_id: str, ...) -> Product`
Update an existing product.

**Parameters:**
- `product_id` (str): ID of the product to update
- `description` (str, optional): New description
- `units_in_stock` (int, optional): New stock count
- `unit_price` (float, optional): New price
- `warehouse_name` (str, optional): New warehouse name
- `warehouse_location` (str, optional): New warehouse location

**Returns:** Updated Product object

**Raises:**
- `ProductNotFoundError`: Product not found
- `ValidationError`: Invalid input
- `DatabaseError`: Database operation failed

#### `activate_product(product_id: str) -> Product`
Activate a product.

#### `deactivate_product(product_id: str) -> Product`
Deactivate a product.

#### `get_product_by_id(product_id: str) -> Product`
Get a product by its ID.

#### `get_products_by_title(title: str) -> List[Product]`
Search products by title (case-insensitive, partial match).

#### `get_products_by_description(description: str) -> List[Product]`
Search products by description (case-insensitive, partial match).

#### `get_all_products(include_inactive: bool = False) -> List[Product]`
Get all products, optionally including inactive ones.

#### `search_products(...) -> List[Product]`
Advanced search with multiple criteria.

**Parameters:**
- `title` (str, optional): Title to search for
- `description` (str, optional): Description to search for
- `warehouse` (str, optional): Warehouse name to search for
- `include_inactive` (bool): Include inactive products

**Returns:** List of matching products

## Data Models

### Product
- `product_id` (str): Auto-generated sequential ID (PROD-0001, PROD-0002, etc.)
- `title` (str): Product title
- `description` (str): Product description
- `units_in_stock` (int): Available units
- `unit_price` (float): Price per unit
- `warehouse` (Warehouse): Warehouse information
- `is_active` (bool): Active status

### Warehouse
- `name` (str): Warehouse name
- `location` (str): Warehouse location

## Exceptions

- `ProductManagerError`: Base exception
- `ProductNotFoundError`: Product not found
- `ValidationError`: Input validation failed
- `DatabaseError`: Database operation failed

## Logging

Configure logging:

```python
from product_manager.logger import setup_logging

setup_logging(
    log_level="INFO",
    log_file="product_manager.log"
)
```

## Example

Run the example script:

```bash
python tests/example_usage.py
```

## Loading Sample Data

To populate the database with 50 sample Indian e-commerce products:

```bash
python scripts/load_data.py
```

This will create sample products from various Indian warehouses including:
- Smartphones (Xiaomi, Samsung, Realme, OnePlus, Vivo)
- Laptops (HP, Lenovo, Dell, ASUS, Acer)
- Headphones & Earbuds (boAt, Noise, Sony, JBL)
- Smart TVs (Mi, Samsung, LG, OnePlus, Sony)
- Tablets, Smartwatches, Cameras, Gaming Consoles
- Power Banks, Computer Peripherals, Audio Systems

Warehouses across India:
- Mumbai Electronics Hub (Maharashtra)
- Delhi Tech Centre (New Delhi)
- Bangalore Silicon Valley (Karnataka)
- Hyderabad Cyber Centre (Telangana)
- Pune Electronics Park (Maharashtra)
- Chennai IT Hub (Tamil Nadu)
- Kolkata Tech Zone (West Bengal)
- Ahmedabad Distribution Hub (Gujarat)
- Jaipur Electronics Centre (Rajasthan)
- Indore Tech Depot (Madhya Pradesh)

## MCP Server

The package includes a FastMCP server that exposes product management capabilities via the Model Context Protocol.

### Starting the MCP Server

```bash
# Install dependencies first
pip install -r requirements.txt

# Start the server
python run_mcp_server.py
```

The server will start on `http://0.0.0.0:8000` by default. You can customize the host and port:

```bash
python run_mcp_server.py --host 127.0.0.1 --port 9000
```

### MCP Server Features

**Transport:** Streamable HTTP (Server-Sent Events)

**Endpoint:** `http://localhost:8000/mcp/`

**Resources:**
- `product://sample` - Sample product data
- `product://warehouses` - List of available warehouses

**Prompts:**
- `add-product` - Template for adding products
- `search-products` - Template for searching products

**Tools:**
- `add_product` - Add a new product
- `get_product` - Get product by ID
- `get_all_products` - List all products with filters
- `search_products` - Search by title/description
- `update_product` - Update product information
- `delete_product` - Deactivate a product
- `update_stock` - Update stock quantity
- `activate_product` - Activate a product
- `deactivate_product` - Deactivate a product
- `get_warehouse_inventory` - Get warehouse statistics
- `get_products_by_warehouse` - List products by warehouse

### Connecting to the MCP Server

The server uses Streamable HTTP transport. Connect with:

```
URL: http://localhost:8000/mcp/
Headers:
  - Content-Type: application/json
  - Accept: application/json, text/event-stream
```

### Auto-loading Sample Data

Set `LOAD_SAMPLE_DATA=true` in `.env` to automatically load 50 sample products on server startup.

## Database Schema

The package uses SQLAlchemy ORM to manage the following database structure:

**ProductModel** (products table):
- `product_id` (String, Primary Key): Sequential ID (PROD-0001, etc.)
- `title` (String, Indexed): Product title
- `description` (String): Product description
- `units_in_stock` (Integer): Available units (≥ 0)
- `unit_price` (Float): Price per unit (> 0)
- `warehouse_name` (String, Indexed): Warehouse name
- `warehouse_location` (String): Warehouse location
- `is_active` (Boolean, Indexed): Active status
- `created_at` (DateTime): Creation timestamp
- `updated_at` (DateTime): Last update timestamp

**ProductSequence** (product_sequence table):
- Manages sequential product ID generation

All tables are created automatically with proper constraints and indexes for optimized search performance.

## License

MIT License
