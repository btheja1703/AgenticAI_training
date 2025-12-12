"""
Main ProductManager class for managing e-commerce products.
"""

import logging
from typing import List, Optional
from sqlalchemy import or_, func
from .database import Database
from .models import Product, Warehouse, ProductModel
from .exceptions import ProductNotFoundError, ValidationError, DatabaseError

logger = logging.getLogger(__name__)


class ProductManager:
    """Manages products in an e-commerce electronic store."""
    
    def __init__(self, db_path: str = None):
        """
        Initialize the ProductManager.
        
        Args:
            db_path: Path to the SQLite database file (optional, uses config if not provided)
        """
        self.db = Database(db_path)
        logger.info("ProductManager initialized")
    
    def add_product(
        self,
        title: str,
        description: str,
        units_in_stock: int,
        unit_price: float,
        warehouse_name: str,
        warehouse_location: str
    ) -> Product:
        """
        Add a new product to the database.
        
        Args:
            title: Product title
            description: Product description
            units_in_stock: Number of units available
            unit_price: Price per unit
            warehouse_name: Name of the warehouse
            warehouse_location: Location of the warehouse
            
        Returns:
            Product: The created product
            
        Raises:
            ValidationError: If input validation fails
            DatabaseError: If database operation fails
        """
        try:
            # Create warehouse
            warehouse = Warehouse(name=warehouse_name, location=warehouse_location)
            
            # Generate product ID
            product_id = self.db.get_next_product_id()
            
            # Create product (validation happens in __post_init__)
            product = Product(
                product_id=product_id,
                title=title,
                description=description,
                units_in_stock=units_in_stock,
                unit_price=unit_price,
                warehouse=warehouse,
                is_active=True
            )
            
            # Convert to ORM model and insert into database
            with self.db.get_session() as session:
                product_model = product.to_model()
                session.add(product_model)
                session.commit()
            
            logger.info(f"Added product: {product_id} - {title}")
            return product
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            raise ValidationError(str(e))
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Failed to add product: {e}")
            raise DatabaseError(f"Failed to add product: {e}")
    
    def update_product(
        self,
        product_id: str,
        description: Optional[str] = None,
        units_in_stock: Optional[int] = None,
        unit_price: Optional[float] = None,
        warehouse_name: Optional[str] = None,
        warehouse_location: Optional[str] = None
    ) -> Product:
        """
        Update an existing product.
        
        Args:
            product_id: ID of the product to update
            description: New description (optional)
            units_in_stock: New units in stock (optional)
            unit_price: New unit price (optional)
            warehouse_name: New warehouse name (optional)
            warehouse_location: New warehouse location (optional)
            
        Returns:
            Product: The updated product
            
        Raises:
            ProductNotFoundError: If product is not found
            ValidationError: If input validation fails
            DatabaseError: If database operation fails
        """
        try:
            # Validate inputs
            if units_in_stock is not None and units_in_stock < 0:
                raise ValidationError("Units in stock cannot be negative")
            if unit_price is not None and unit_price <= 0:
                raise ValidationError("Unit price must be greater than zero")
            if warehouse_name is not None and not warehouse_name.strip():
                raise ValidationError("Warehouse name cannot be empty")
            if warehouse_location is not None and not warehouse_location.strip():
                raise ValidationError("Warehouse location cannot be empty")
            if description is not None and not description.strip():
                raise ValidationError("Description cannot be empty")
            
            with self.db.get_session() as session:
                # Get existing product
                product_model = session.query(ProductModel).filter_by(product_id=product_id).first()
                
                if not product_model:
                    logger.warning(f"Product not found: {product_id}")
                    raise ProductNotFoundError(f"Product with ID '{product_id}' not found")
                
                # Update fields
                has_changes = False
                if description is not None:
                    product_model.description = description
                    has_changes = True
                
                if units_in_stock is not None:
                    product_model.units_in_stock = units_in_stock
                    has_changes = True
                
                if unit_price is not None:
                    product_model.unit_price = unit_price
                    has_changes = True
                
                if warehouse_name is not None:
                    product_model.warehouse_name = warehouse_name
                    has_changes = True
                
                if warehouse_location is not None:
                    product_model.warehouse_location = warehouse_location
                    has_changes = True
                
                if not has_changes:
                    logger.warning(f"No fields to update for product {product_id}")
                    return product_model.to_product()
                
                session.commit()
            
            logger.info(f"Updated product: {product_id}")
            return self.get_product_by_id(product_id)
            
        except (ProductNotFoundError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Failed to update product: {e}")
            raise DatabaseError(f"Failed to update product: {e}")
    
    def activate_product(self, product_id: str) -> Product:
        """
        Activate a product.
        
        Args:
            product_id: ID of the product to activate
            
        Returns:
            Product: The activated product
            
        Raises:
            ProductNotFoundError: If product is not found
        """
        return self._set_product_status(product_id, True)
    
    def deactivate_product(self, product_id: str) -> Product:
        """
        Deactivate a product.
        
        Args:
            product_id: ID of the product to deactivate
            
        Returns:
            Product: The deactivated product
            
        Raises:
            ProductNotFoundError: If product is not found
        """
        return self._set_product_status(product_id, False)
    
    def _set_product_status(self, product_id: str, is_active: bool) -> Product:
        """
        Set the active status of a product.
        
        Args:
            product_id: ID of the product
            is_active: New active status
            
        Returns:
            Product: The updated product
        """
        try:
            with self.db.get_session() as session:
                product_model = session.query(ProductModel).filter_by(product_id=product_id).first()
                
                if not product_model:
                    logger.warning(f"Product not found: {product_id}")
                    raise ProductNotFoundError(f"Product with ID '{product_id}' not found")
                
                product_model.is_active = is_active
                session.commit()
            
            status = "activated" if is_active else "deactivated"
            logger.info(f"Product {product_id} {status}")
            return self.get_product_by_id(product_id)
            
        except ProductNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to set product status: {e}")
            raise DatabaseError(f"Failed to set product status: {e}")
    
    def get_product_by_id(self, product_id: str) -> Product:
        """
        Get a product by its ID.
        
        Args:
            product_id: ID of the product
            
        Returns:
            Product: The product
            
        Raises:
            ProductNotFoundError: If product is not found
        """
        try:
            with self.db.get_session() as session:
                product_model = session.query(ProductModel).filter_by(product_id=product_id).first()
            
                if not product_model:
                    logger.warning(f"Product not found: {product_id}")
                    raise ProductNotFoundError(f"Product with ID '{product_id}' not found")
                
                # Convert to Product dataclass within session
                return product_model.to_product()
            
        except ProductNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to get product: {e}")
            raise DatabaseError(f"Failed to get product: {e}")
    
    def get_products_by_title(self, title: str) -> List[Product]:
        """
        Get products by title (partial match, case-insensitive).
        
        Args:
            title: Title to search for
            
        Returns:
            List[Product]: List of matching products
        """
        try:
            with self.db.get_session() as session:
                product_models = session.query(ProductModel).filter(
                    func.lower(ProductModel.title).like(f"%{title.lower()}%")
                ).order_by(ProductModel.product_id).all()
                
                # Convert to Product dataclass within session
                products = [model.to_product() for model in product_models]
            
            logger.info(f"Found {len(products)} products matching title='{title}'")
            return products
            
        except Exception as e:
            logger.error(f"Failed to search products: {e}")
            raise DatabaseError(f"Failed to search products: {e}")
    
    def get_products_by_description(self, description: str) -> List[Product]:
        """
        Get products by description (partial match, case-insensitive).
        
        Args:
            description: Description to search for
            
        Returns:
            List[Product]: List of matching products
        """
        try:
            with self.db.get_session() as session:
                product_models = session.query(ProductModel).filter(
                    func.lower(ProductModel.description).like(f"%{description.lower()}%")
                ).order_by(ProductModel.product_id).all()
                
                # Convert to Product dataclass within session
                products = [model.to_product() for model in product_models]
            
            logger.info(f"Found {len(products)} products matching description='{description}'")
            return products
            
        except Exception as e:
            logger.error(f"Failed to search products: {e}")
            raise DatabaseError(f"Failed to search products: {e}")
    
    def get_all_products(self, include_inactive: bool = False) -> List[Product]:
        """
        Get all products.
        
        Args:
            include_inactive: Whether to include inactive products
            
        Returns:
            List[Product]: List of all products
        """
        try:
            with self.db.get_session() as session:
                query = session.query(ProductModel)
                
                if not include_inactive:
                    query = query.filter_by(is_active=True)
                
                product_models = query.order_by(ProductModel.product_id).all()
                
                # Convert to Product dataclass within session
                products = [model.to_product() for model in product_models]
            
            logger.info(f"Retrieved {len(products)} products")
            return products
            
        except Exception as e:
            logger.error(f"Failed to get all products: {e}")
            raise DatabaseError(f"Failed to get all products: {e}")
    
    def search_products(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        warehouse: Optional[str] = None,
        include_inactive: bool = False
    ) -> List[Product]:
        """
        Search products by multiple criteria.
        
        Args:
            title: Title to search for (partial match)
            description: Description to search for (partial match)
            warehouse: Warehouse name to search for (partial match)
            include_inactive: Whether to include inactive products
            
        Returns:
            List[Product]: List of matching products
        """
        try:
            with self.db.get_session() as session:
                query = session.query(ProductModel)
                
                # Build filter conditions
                if title:
                    query = query.filter(func.lower(ProductModel.title).like(f"%{title.lower()}%"))
                
                if description:
                    query = query.filter(func.lower(ProductModel.description).like(f"%{description.lower()}%"))
                
                if warehouse:
                    query = query.filter(func.lower(ProductModel.warehouse_name).like(f"%{warehouse.lower()}%"))
                
                if not include_inactive:
                    query = query.filter_by(is_active=True)
                
                product_models = query.order_by(ProductModel.product_id).all()
                
                # Convert to Product dataclass within session
                products = [model.to_product() for model in product_models]
            
            logger.info(f"Search returned {len(products)} products")
            return products
            
        except Exception as e:
            logger.error(f"Failed to search products: {e}")
            raise DatabaseError(f"Failed to search products: {e}")
    
    def get_warehouse_inventory(self, warehouse_name: str) -> dict:
        """
        Get inventory statistics for a specific warehouse.
        
        Args:
            warehouse_name: Name of the warehouse
            
        Returns:
            dict: Dictionary containing warehouse statistics
                - warehouse_name: Name of the warehouse
                - total_products: Total number of products
                - total_units: Total units in stock
                - total_value: Total inventory value
                - avg_price: Average product price
        """
        try:
            with self.db.get_session() as session:
                products = session.query(ProductModel).filter(
                    func.lower(ProductModel.warehouse_name) == warehouse_name.lower()
                ).all()
                
                if not products:
                    return {
                        "warehouse_name": warehouse_name,
                        "total_products": 0,
                        "total_units": 0,
                        "total_value": 0.0,
                        "avg_price": 0.0
                    }
                
                total_products = len(products)
                total_units = sum(p.units_in_stock for p in products)
                total_value = sum(p.units_in_stock * p.unit_price for p in products)
                avg_price = sum(p.unit_price for p in products) / total_products if total_products > 0 else 0.0
                
                stats = {
                    "warehouse_name": warehouse_name,
                    "total_products": total_products,
                    "total_units": total_units,
                    "total_value": total_value,
                    "avg_price": avg_price
                }
            
            logger.info(f"Retrieved warehouse inventory for {warehouse_name}")
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get warehouse inventory: {e}")
            raise DatabaseError(f"Failed to get warehouse inventory: {e}")
    
    def get_all_warehouses(self) -> List[str]:
        """
        Get a list of all unique warehouse names.
        
        Returns:
            List[str]: List of warehouse names
        """
        try:
            with self.db.get_session() as session:
                warehouses = session.query(ProductModel.warehouse_name).distinct().all()
                warehouse_list = [w[0] for w in warehouses]
            
            logger.info(f"Retrieved {len(warehouse_list)} warehouses")
            return sorted(warehouse_list)
            
        except Exception as e:
            logger.error(f"Failed to get warehouses: {e}")
            raise DatabaseError(f"Failed to get warehouses: {e}")
    
    def update_stock(self, product_id: str, units_in_stock: int) -> Product:
        """
        Update only the stock quantity for a product.
        
        Args:
            product_id: ID of the product
            units_in_stock: New stock quantity
            
        Returns:
            Product: The updated product
            
        Raises:
            ProductNotFoundError: If product is not found
            ValidationError: If stock quantity is invalid
        """
        return self.update_product(product_id, units_in_stock=units_in_stock)
    
    def _search_products(self, field: str, value: str) -> List[Product]:
        """
        Search products by a specific field.
        
        Args:
            field: Field name to search in
            value: Value to search for
            
        Returns:
            List[Product]: List of matching products
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                query = f"SELECT * FROM products WHERE {field} LIKE ? COLLATE NOCASE ORDER BY product_id"
                cursor.execute(query, (f"%{value}%",))
                rows = cursor.fetchall()
            
            products = [self._row_to_product(row) for row in rows]
            logger.info(f"Found {len(products)} products matching {field}='{value}'")
            return products
            
        except Exception as e:
            logger.error(f"Failed to search products: {e}")
            raise DatabaseError(f"Failed to search products: {e}")
    
    def _row_to_product(self, row) -> Product:
        """
        Convert a database row to a Product object.
        
        Args:
            row: Database row
            
        Returns:
            Product: Product instance
        """
        warehouse = Warehouse(
            name=row["warehouse_name"],
            location=row["warehouse_location"]
        )
        
        return Product(
            product_id=row["product_id"],
            title=row["title"],
            description=row["description"],
            units_in_stock=row["units_in_stock"],
            unit_price=row["unit_price"],
            warehouse=warehouse,
            is_active=bool(row["is_active"])
        )
