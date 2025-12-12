"""
Example usage of the product_manager package.
"""

from product_manager import ProductManager
from product_manager.exceptions import ProductNotFoundError, ValidationError
from product_manager.logger import setup_logging


def main():
    """Demonstrate the product manager functionality."""
    
    # Setup logging
    setup_logging(log_level="INFO", log_file="logs/product_manager.log")
    
    # Initialize the product manager (uses config from .env)
    pm = ProductManager()
    
    print("=" * 60)
    print("Product Manager - E-commerce Electronic Store")
    print("=" * 60)
    
    # 1. Add products
    print("\n1. Adding products...")
    try:
        product1 = pm.add_product(
            title="Samsung Galaxy S23 Ultra",
            description="Flagship smartphone with 200MP camera and S Pen",
            units_in_stock=50,
            unit_price=1199.99,
            warehouse_name="West Coast Distribution Center",
            warehouse_location="Los Angeles, CA"
        )
        print(f"   ✓ Added: {product1.product_id} - {product1.title}")
        
        product2 = pm.add_product(
            title="Apple MacBook Pro 16",
            description="M3 Max chip, 16-inch Liquid Retina XDR display",
            units_in_stock=30,
            unit_price=2499.99,
            warehouse_name="East Coast Distribution Center",
            warehouse_location="New York, NY"
        )
        print(f"   ✓ Added: {product2.product_id} - {product2.title}")
        
        product3 = pm.add_product(
            title="Sony WH-1000XM5 Headphones",
            description="Industry-leading noise canceling wireless headphones",
            units_in_stock=100,
            unit_price=399.99,
            warehouse_name="Midwest Distribution Center",
            warehouse_location="Chicago, IL"
        )
        print(f"   ✓ Added: {product3.product_id} - {product3.title}")
        
        product4 = pm.add_product(
            title="Samsung 65\" QLED TV",
            description="4K Ultra HD Smart TV with Quantum Processor",
            units_in_stock=25,
            unit_price=1499.99,
            warehouse_name="West Coast Distribution Center",
            warehouse_location="Los Angeles, CA"
        )
        print(f"   ✓ Added: {product4.product_id} - {product4.title}")
        
    except ValidationError as e:
        print(f"   ✗ Validation error: {e}")
    
    # 2. Get all products
    print("\n2. Retrieving all products...")
    all_products = pm.get_all_products()
    print(f"   Total products: {len(all_products)}")
    for product in all_products:
        print(f"   • {product.product_id}: {product.title} - ${product.unit_price} "
              f"(Stock: {product.units_in_stock}) - {product.warehouse.name}")
    
    # 3. Update product
    print("\n3. Updating product...")
    try:
        updated = pm.update_product(
            product_id="PROD-0001",
            description="Flagship smartphone with 200MP camera, S Pen, and 5G connectivity",
            units_in_stock=45,
            unit_price=1149.99
        )
        print(f"   ✓ Updated {updated.product_id}:")
        print(f"     - New price: ${updated.unit_price}")
        print(f"     - New stock: {updated.units_in_stock}")
    except ProductNotFoundError as e:
        print(f"   ✗ {e}")
    
    # 4. Search by title
    print("\n4. Searching by title (Samsung)...")
    samsung_products = pm.get_products_by_title("Samsung")
    print(f"   Found {len(samsung_products)} products:")
    for product in samsung_products:
        print(f"   • {product.product_id}: {product.title}")
    
    # 5. Search by description
    print("\n5. Searching by description (wireless)...")
    wireless_products = pm.get_products_by_description("wireless")
    print(f"   Found {len(wireless_products)} products:")
    for product in wireless_products:
        print(f"   • {product.product_id}: {product.title}")
    
    # 6. Advanced search
    print("\n6. Advanced search (West Coast warehouse)...")
    west_coast_products = pm.search_products(warehouse="West Coast")
    print(f"   Found {len(west_coast_products)} products:")
    for product in west_coast_products:
        print(f"   • {product.product_id}: {product.title} - {product.warehouse.name}")
    
    # 7. Deactivate product
    print("\n7. Deactivating product PROD-0003...")
    try:
        deactivated = pm.deactivate_product("PROD-0003")
        print(f"   ✓ Deactivated: {deactivated.product_id} - {deactivated.title}")
        print(f"     Active status: {deactivated.is_active}")
    except ProductNotFoundError as e:
        print(f"   ✗ {e}")
    
    # 8. Get all active products (should exclude deactivated one)
    print("\n8. Retrieving all active products...")
    active_products = pm.get_all_products(include_inactive=False)
    print(f"   Active products: {len(active_products)}")
    for product in active_products:
        print(f"   • {product.product_id}: {product.title} (Active: {product.is_active})")
    
    # 9. Reactivate product
    print("\n9. Reactivating product PROD-0003...")
    try:
        reactivated = pm.activate_product("PROD-0003")
        print(f"   ✓ Reactivated: {reactivated.product_id} - {reactivated.title}")
        print(f"     Active status: {reactivated.is_active}")
    except ProductNotFoundError as e:
        print(f"   ✗ {e}")
    
    # 10. Get product by ID
    print("\n10. Getting product by ID (PROD-0002)...")
    try:
        product = pm.get_product_by_id("PROD-0002")
        print(f"   Product Details:")
        print(f"   • ID: {product.product_id}")
        print(f"   • Title: {product.title}")
        print(f"   • Description: {product.description}")
        print(f"   • Price: ${product.unit_price}")
        print(f"   • Stock: {product.units_in_stock}")
        print(f"   • Warehouse: {product.warehouse.name}, {product.warehouse.location}")
        print(f"   • Active: {product.is_active}")
    except ProductNotFoundError as e:
        print(f"   ✗ {e}")
    
    # 11. Validation error example
    print("\n11. Testing validation (invalid price)...")
    try:
        pm.add_product(
            title="Invalid Product",
            description="This should fail",
            units_in_stock=10,
            unit_price=-50.00,  # Invalid price
            warehouse_name="Test Warehouse",
            warehouse_location="Test Location"
        )
    except ValidationError as e:
        print(f"   ✓ Validation correctly prevented invalid data: {e}")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
