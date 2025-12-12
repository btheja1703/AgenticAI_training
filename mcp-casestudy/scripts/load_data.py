"""
Load sample data script for the product manager.

This script populates the database with 50 sample Indian e-commerce electronic products
from various warehouses across India.
"""

import sys
from pathlib import Path

# Add parent directory to path to import product_manager
sys.path.insert(0, str(Path(__file__).parent.parent))

from product_manager import ProductManager
from product_manager.logger import setup_logging
from product_manager.exceptions import ValidationError


# Sample product data with Indian e-commerce products
SAMPLE_PRODUCTS = [
    # Smartphones
    {
        "title": "Xiaomi Redmi Note 12 Pro",
        "description": "6.67 inch AMOLED display, 50MP camera, 5000mAh battery with 67W fast charging",
        "units_in_stock": 150,
        "unit_price": 23999.00,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra"
    },
    {
        "title": "Samsung Galaxy M34 5G",
        "description": "6.5 inch Super AMOLED, Exynos 1280, 6000mAh battery, 50MP triple camera",
        "units_in_stock": 120,
        "unit_price": 18999.00,
        "warehouse_name": "Delhi Tech Centre",
        "warehouse_location": "Nehru Place, New Delhi"
    },
    {
        "title": "Realme 11 Pro Plus 5G",
        "description": "Curved AMOLED display, MediaTek Dimensity 7050, 200MP OIS camera",
        "units_in_stock": 95,
        "unit_price": 27999.00,
        "warehouse_name": "Bangalore Silicon Valley",
        "warehouse_location": "Whitefield, Bangalore, Karnataka"
    },
    {
        "title": "OnePlus Nord CE 3 Lite",
        "description": "6.72 inch display, Snapdragon 695, 108MP main camera, 5000mAh battery",
        "units_in_stock": 110,
        "unit_price": 19999.00,
        "warehouse_name": "Hyderabad Cyber Centre",
        "warehouse_location": "HITEC City, Hyderabad, Telangana"
    },
    {
        "title": "Vivo V29 5G",
        "description": "50MP Eye AF camera, Aura Light Portrait, Snapdragon 778G, 4600mAh battery",
        "units_in_stock": 80,
        "unit_price": 32999.00,
        "warehouse_name": "Pune Electronics Park",
        "warehouse_location": "Hinjewadi, Pune, Maharashtra"
    },
    
    # Laptops
    {
        "title": "HP 14s Ryzen 5 Laptop",
        "description": "14 inch FHD, AMD Ryzen 5 5500U, 8GB RAM, 512GB SSD, Windows 11",
        "units_in_stock": 65,
        "unit_price": 42990.00,
        "warehouse_name": "Chennai IT Hub",
        "warehouse_location": "Sholinganallur, Chennai, Tamil Nadu"
    },
    {
        "title": "Lenovo IdeaPad Slim 3",
        "description": "15.6 inch FHD, Intel Core i5 12th Gen, 16GB RAM, 512GB SSD",
        "units_in_stock": 55,
        "unit_price": 51990.00,
        "warehouse_name": "Kolkata Tech Zone",
        "warehouse_location": "Salt Lake Sector V, Kolkata, West Bengal"
    },
    {
        "title": "Dell Inspiron 3520",
        "description": "15.6 inch FHD, Intel Core i3 12th Gen, 8GB RAM, 512GB SSD, Carbon Black",
        "units_in_stock": 70,
        "unit_price": 38990.00,
        "warehouse_name": "Ahmedabad Distribution Hub",
        "warehouse_location": "Bopal, Ahmedabad, Gujarat"
    },
    {
        "title": "ASUS VivoBook 15",
        "description": "15.6 inch FHD, AMD Ryzen 7 5700U, 16GB RAM, 512GB SSD, Backlit keyboard",
        "units_in_stock": 48,
        "unit_price": 54990.00,
        "warehouse_name": "Jaipur Electronics Centre",
        "warehouse_location": "Malviya Nagar, Jaipur, Rajasthan"
    },
    {
        "title": "Acer Aspire 5 Gaming",
        "description": "15.6 inch FHD, Intel Core i5 11th Gen, NVIDIA GTX 1650, 8GB RAM, 512GB SSD",
        "units_in_stock": 42,
        "unit_price": 59990.00,
        "warehouse_name": "Indore Tech Depot",
        "warehouse_location": "Vijay Nagar, Indore, Madhya Pradesh"
    },
    
    # Headphones & Earbuds
    {
        "title": "boAt Airdopes 141",
        "description": "42H playtime, ENx tech, ASAP charge, 8mm drivers, Bluetooth v5.1",
        "units_in_stock": 200,
        "unit_price": 1299.00,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra"
    },
    {
        "title": "Noise Buds VS104",
        "description": "Quad Mic ENC, 45H playtime, 10mm driver, Instacharge, IPX5",
        "units_in_stock": 180,
        "unit_price": 1499.00,
        "warehouse_name": "Delhi Tech Centre",
        "warehouse_location": "Nehru Place, New Delhi"
    },
    {
        "title": "OnePlus Bullets Z2 Bluetooth",
        "description": "30H battery, Fast Charge, Bombastic Bass, IP55 rating",
        "units_in_stock": 140,
        "unit_price": 2299.00,
        "warehouse_name": "Bangalore Silicon Valley",
        "warehouse_location": "Whitefield, Bangalore, Karnataka"
    },
    {
        "title": "Sony WH-CH520 Wireless",
        "description": "50H battery, Multipoint connection, DSEE sound enhancement, Lightweight",
        "units_in_stock": 90,
        "unit_price": 3490.00,
        "warehouse_name": "Hyderabad Cyber Centre",
        "warehouse_location": "HITEC City, Hyderabad, Telangana"
    },
    {
        "title": "JBL Tune 510BT Wireless",
        "description": "40H battery, Pure Bass sound, Voice Assistant, Foldable design",
        "units_in_stock": 105,
        "unit_price": 2799.00,
        "warehouse_name": "Pune Electronics Park",
        "warehouse_location": "Hinjewadi, Pune, Maharashtra"
    },
    
    # Smart TVs
    {
        "title": "Mi 108 cm 4K Ultra HD Smart TV",
        "description": "43 inch 4K LED, Android TV 11, Dolby Audio, 20W speakers, Vivid Picture Engine",
        "units_in_stock": 75,
        "unit_price": 27999.00,
        "warehouse_name": "Chennai IT Hub",
        "warehouse_location": "Sholinganallur, Chennai, Tamil Nadu"
    },
    {
        "title": "Samsung 108 cm Crystal 4K Neo",
        "description": "43 inch 4K UHD, Crystal Processor 4K, Smart TV powered by Tizen, Q-Symphony",
        "units_in_stock": 60,
        "unit_price": 32990.00,
        "warehouse_name": "Kolkata Tech Zone",
        "warehouse_location": "Salt Lake Sector V, Kolkata, West Bengal"
    },
    {
        "title": "LG 139 cm 4K Ultra HD Smart TV",
        "description": "55 inch 4K LED, WebOS, AI ThinQ, α5 Gen6 AI Processor, Magic Remote",
        "units_in_stock": 45,
        "unit_price": 49990.00,
        "warehouse_name": "Ahmedabad Distribution Hub",
        "warehouse_location": "Bopal, Ahmedabad, Gujarat"
    },
    {
        "title": "OnePlus 80 cm Y Series HD Smart TV",
        "description": "32 inch HD Ready, Android TV 11, Bezel-less design, 20W Dolby Audio",
        "units_in_stock": 100,
        "unit_price": 13999.00,
        "warehouse_name": "Jaipur Electronics Centre",
        "warehouse_location": "Malviya Nagar, Jaipur, Rajasthan"
    },
    {
        "title": "Sony Bravia 164 cm 4K Ultra HD Smart TV",
        "description": "65 inch 4K LED, Google TV, 4K HDR, X1 4K Processor, Triluminos Pro",
        "units_in_stock": 35,
        "unit_price": 84990.00,
        "warehouse_name": "Indore Tech Depot",
        "warehouse_location": "Vijay Nagar, Indore, Madhya Pradesh"
    },
    
    # Tablets
    {
        "title": "Xiaomi Pad 6",
        "description": "11 inch 2.8K display, Snapdragon 870, 8GB RAM, 256GB storage, 8840mAh battery",
        "units_in_stock": 85,
        "unit_price": 26999.00,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra"
    },
    {
        "title": "Samsung Galaxy Tab S9 FE",
        "description": "10.9 inch display, Exynos 1380, S Pen included, 8000mAh battery, IP68",
        "units_in_stock": 70,
        "unit_price": 36999.00,
        "warehouse_name": "Delhi Tech Centre",
        "warehouse_location": "Nehru Place, New Delhi"
    },
    {
        "title": "OnePlus Pad",
        "description": "11.61 inch 2.8K display, MediaTek Dimensity 9000, 8GB RAM, 9510mAh battery",
        "units_in_stock": 55,
        "unit_price": 37999.00,
        "warehouse_name": "Bangalore Silicon Valley",
        "warehouse_location": "Whitefield, Bangalore, Karnataka"
    },
    {
        "title": "Lenovo Tab M10 FHD Plus",
        "description": "10.3 inch FHD, MediaTek Helio G80, 4GB RAM, 64GB storage, Dual speakers",
        "units_in_stock": 95,
        "unit_price": 13999.00,
        "warehouse_name": "Hyderabad Cyber Centre",
        "warehouse_location": "HITEC City, Hyderabad, Telangana"
    },
    {
        "title": "Realme Pad 2",
        "description": "11.5 inch 2K display, MediaTek Helio G99, 8GB RAM, Quad speakers, 8360mAh",
        "units_in_stock": 78,
        "unit_price": 19999.00,
        "warehouse_name": "Pune Electronics Park",
        "warehouse_location": "Hinjewadi, Pune, Maharashtra"
    },
    
    # Smartwatches
    {
        "title": "Fire-Boltt Phoenix Pro",
        "description": "1.39 inch AMOLED, Bluetooth calling, 120+ sports modes, SpO2 monitoring",
        "units_in_stock": 160,
        "unit_price": 2499.00,
        "warehouse_name": "Chennai IT Hub",
        "warehouse_location": "Sholinganallur, Chennai, Tamil Nadu"
    },
    {
        "title": "boAt Wave Call",
        "description": "1.83 inch HD display, Advanced Bluetooth calling, 7 days battery, IP68",
        "units_in_stock": 145,
        "unit_price": 2299.00,
        "warehouse_name": "Kolkata Tech Zone",
        "warehouse_location": "Salt Lake Sector V, Kolkata, West Bengal"
    },
    {
        "title": "Noise Pulse 2 Max",
        "description": "1.85 inch TFT, Bluetooth calling, 100+ watch faces, 10 days battery",
        "units_in_stock": 135,
        "unit_price": 2799.00,
        "warehouse_name": "Ahmedabad Distribution Hub",
        "warehouse_location": "Bopal, Ahmedabad, Gujarat"
    },
    {
        "title": "Amazfit GTS 4 Mini",
        "description": "1.65 inch AMOLED, GPS, 120+ sports modes, 15 days battery, Alexa built-in",
        "units_in_stock": 88,
        "unit_price": 7999.00,
        "warehouse_name": "Jaipur Electronics Centre",
        "warehouse_location": "Malviya Nagar, Jaipur, Rajasthan"
    },
    {
        "title": "Samsung Galaxy Fit3",
        "description": "1.6 inch AMOLED, 100+ workouts, 13 days battery, 5ATM water resistant",
        "units_in_stock": 110,
        "unit_price": 5999.00,
        "warehouse_name": "Indore Tech Depot",
        "warehouse_location": "Vijay Nagar, Indore, Madhya Pradesh"
    },
    
    # Cameras & Photography
    {
        "title": "Canon EOS 1500D DSLR",
        "description": "24.1MP sensor, Full HD video, WiFi/NFC, 18-55mm lens kit",
        "units_in_stock": 45,
        "unit_price": 31999.00,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra"
    },
    {
        "title": "Nikon D3500 DSLR Camera",
        "description": "24.2MP DX-format sensor, Full HD 1080p, Guide Mode, 18-55mm VR lens",
        "units_in_stock": 38,
        "unit_price": 34999.00,
        "warehouse_name": "Delhi Tech Centre",
        "warehouse_location": "Nehru Place, New Delhi"
    },
    {
        "title": "Sony Alpha ILCE-6100Y",
        "description": "24.2MP APS-C sensor, 4K video, Real-time Eye AF, Double zoom lens kit",
        "units_in_stock": 30,
        "unit_price": 69990.00,
        "warehouse_name": "Bangalore Silicon Valley",
        "warehouse_location": "Whitefield, Bangalore, Karnataka"
    },
    {
        "title": "GoPro HERO11 Black",
        "description": "5.3K60 video, 27MP photos, HyperSmooth 5.0, Waterproof to 10m",
        "units_in_stock": 52,
        "unit_price": 44999.00,
        "warehouse_name": "Hyderabad Cyber Centre",
        "warehouse_location": "HITEC City, Hyderabad, Telangana"
    },
    {
        "title": "DJI Mini 3 Pro Drone",
        "description": "4K HDR video, 48MP camera, 34 min flight time, Obstacle sensing",
        "units_in_stock": 28,
        "unit_price": 61999.00,
        "warehouse_name": "Pune Electronics Park",
        "warehouse_location": "Hinjewadi, Pune, Maharashtra"
    },
    
    # Gaming Consoles & Accessories
    {
        "title": "Sony PlayStation 5 Digital Edition",
        "description": "Ultra-high speed SSD, 4K gaming, Ray tracing, 3D audio, DualSense controller",
        "units_in_stock": 35,
        "unit_price": 44990.00,
        "warehouse_name": "Chennai IT Hub",
        "warehouse_location": "Sholinganallur, Chennai, Tamil Nadu"
    },
    {
        "title": "Xbox Series S Console",
        "description": "512GB SSD, 1440p gaming, 120fps, Game Pass compatible, All-digital",
        "units_in_stock": 42,
        "unit_price": 37990.00,
        "warehouse_name": "Kolkata Tech Zone",
        "warehouse_location": "Salt Lake Sector V, Kolkata, West Bengal"
    },
    {
        "title": "Nintendo Switch OLED Model",
        "description": "7 inch OLED screen, Enhanced audio, 64GB internal storage, Dock included",
        "units_in_stock": 38,
        "unit_price": 33999.00,
        "warehouse_name": "Ahmedabad Distribution Hub",
        "warehouse_location": "Bopal, Ahmedabad, Gujarat"
    },
    {
        "title": "Logitech G502 Hero Gaming Mouse",
        "description": "25K DPI sensor, 11 programmable buttons, RGB lighting, Adjustable weights",
        "units_in_stock": 125,
        "unit_price": 4995.00,
        "warehouse_name": "Jaipur Electronics Centre",
        "warehouse_location": "Malviya Nagar, Jaipur, Rajasthan"
    },
    {
        "title": "Razer BlackWidow V3 Mechanical Keyboard",
        "description": "Green mechanical switches, RGB Chroma lighting, Wrist rest, Media keys",
        "units_in_stock": 95,
        "unit_price": 8999.00,
        "warehouse_name": "Indore Tech Depot",
        "warehouse_location": "Vijay Nagar, Indore, Madhya Pradesh"
    },
    
    # Power Banks & Chargers
    {
        "title": "Ambrane 27000mAh Power Bank",
        "description": "Fast charging, Triple output, LED display, Li-Polymer battery",
        "units_in_stock": 175,
        "unit_price": 1999.00,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra"
    },
    {
        "title": "Mi 20000mAh Power Bank 3i",
        "description": "18W fast charging, Dual USB output, 12-layer circuit protection",
        "units_in_stock": 155,
        "unit_price": 1799.00,
        "warehouse_name": "Delhi Tech Centre",
        "warehouse_location": "Nehru Place, New Delhi"
    },
    {
        "title": "Anker PowerPort III 65W Charger",
        "description": "3-port USB-C charger, GaN technology, Foldable plug, Universal compatibility",
        "units_in_stock": 130,
        "unit_price": 3999.00,
        "warehouse_name": "Bangalore Silicon Valley",
        "warehouse_location": "Whitefield, Bangalore, Karnataka"
    },
    {
        "title": "OnePlus 80W SuperVOOC Charger",
        "description": "80W fast charging, USB-C cable included, Multiple safety protections",
        "units_in_stock": 145,
        "unit_price": 1999.00,
        "warehouse_name": "Hyderabad Cyber Centre",
        "warehouse_location": "HITEC City, Hyderabad, Telangana"
    },
    {
        "title": "Samsung 25W Super Fast Charger",
        "description": "USB-C PD 3.0, 25W output, Compact design, Universal compatibility",
        "units_in_stock": 168,
        "unit_price": 1299.00,
        "warehouse_name": "Pune Electronics Park",
        "warehouse_location": "Hinjewadi, Pune, Maharashtra"
    },
    
    # Computer Peripherals
    {
        "title": "HP M24 23.8 inch FHD Monitor",
        "description": "23.8 inch IPS, 1920x1080, 75Hz, AMD FreeSync, Tilt adjustment",
        "units_in_stock": 72,
        "unit_price": 9999.00,
        "warehouse_name": "Chennai IT Hub",
        "warehouse_location": "Sholinganallur, Chennai, Tamil Nadu"
    },
    {
        "title": "Logitech MK270r Wireless Combo",
        "description": "Wireless keyboard and mouse, 2.4GHz, Plug and play, 36-month battery life",
        "units_in_stock": 188,
        "unit_price": 1595.00,
        "warehouse_name": "Kolkata Tech Zone",
        "warehouse_location": "Salt Lake Sector V, Kolkata, West Bengal"
    },
    {
        "title": "WD My Passport 2TB External HDD",
        "description": "2TB storage, USB 3.2, Password protection, Automatic backup software",
        "units_in_stock": 105,
        "unit_price": 5999.00,
        "warehouse_name": "Ahmedabad Distribution Hub",
        "warehouse_location": "Bopal, Ahmedabad, Gujarat"
    },
    {
        "title": "Samsung 970 EVO Plus 500GB SSD",
        "description": "NVMe M.2 SSD, 3500MB/s read speed, V-NAND technology, 5-year warranty",
        "units_in_stock": 92,
        "unit_price": 4999.00,
        "warehouse_name": "Jaipur Electronics Centre",
        "warehouse_location": "Malviya Nagar, Jaipur, Rajasthan"
    },
    {
        "title": "TP-Link Archer C6 WiFi Router",
        "description": "AC1200 Dual Band, MU-MIMO, 4 Gigabit ports, Parental controls",
        "units_in_stock": 140,
        "unit_price": 1799.00,
        "warehouse_name": "Indore Tech Depot",
        "warehouse_location": "Vijay Nagar, Indore, Madhya Pradesh"
    },
    
    # Home Audio Systems
    {
        "title": "JBL Flip 6 Portable Speaker",
        "description": "IP67 waterproof, 12H playtime, PartyBoost, Bold JBL Original Pro Sound",
        "units_in_stock": 115,
        "unit_price": 9999.00,
        "warehouse_name": "Mumbai Electronics Hub",
        "warehouse_location": "Andheri East, Mumbai, Maharashtra"
    },
    {
        "title": "Sony SRS-XB13 Wireless Speaker",
        "description": "Extra Bass, 16H battery, IP67 waterproof, Compact design, Type-C charging",
        "units_in_stock": 128,
        "unit_price": 3490.00,
        "warehouse_name": "Delhi Tech Centre",
        "warehouse_location": "Nehru Place, New Delhi"
    },
    {
        "title": "boAt Stone 1508 Bluetooth Speaker",
        "description": "40W RMS output, 7H playtime, RGB LEDs, IPX7, TWS feature",
        "units_in_stock": 142,
        "unit_price": 2999.00,
        "warehouse_name": "Bangalore Silicon Valley",
        "warehouse_location": "Whitefield, Bangalore, Karnataka"
    }
]


def load_sample_data():
    """Load 50 sample Indian e-commerce products into the database."""
    
    # Setup logging
    setup_logging(log_level="INFO")
    
    print("=" * 70)
    print("Product Manager - Sample Data Loader")
    print("=" * 70)
    print("\nInitializing Product Manager...")
    
    # Initialize the product manager (uses config from .env)
    pm = ProductManager()
    
    print(f"Database: {pm.db.db_path}")
    print(f"\nLoading {len(SAMPLE_PRODUCTS)} sample products...\n")
    
    success_count = 0
    error_count = 0
    
    for idx, product_data in enumerate(SAMPLE_PRODUCTS, 1):
        try:
            product = pm.add_product(**product_data)
            print(f"✓ [{idx:2d}/50] Added: {product.product_id} - {product.title[:50]}...")
            success_count += 1
        except ValidationError as e:
            print(f"✗ [{idx:2d}/50] Validation Error: {e}")
            error_count += 1
        except Exception as e:
            print(f"✗ [{idx:2d}/50] Error: {e}")
            error_count += 1
    
    print("\n" + "=" * 70)
    print("Summary:")
    print(f"  Successfully loaded: {success_count} products")
    print(f"  Errors encountered:  {error_count}")
    print("=" * 70)
    
    # Display some statistics
    print("\nDatabase Statistics:")
    all_products = pm.get_all_products(include_inactive=True)
    print(f"  Total products in database: {len(all_products)}")
    
    # Group by warehouse
    warehouses = {}
    for product in all_products:
        warehouse = product.warehouse.name
        if warehouse not in warehouses:
            warehouses[warehouse] = 0
        warehouses[warehouse] += 1
    
    print(f"\nProducts by Warehouse:")
    for warehouse, count in sorted(warehouses.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {warehouse}: {count} products")
    
    # Price statistics
    prices = [p.unit_price for p in all_products]
    if prices:
        print(f"\nPrice Range:")
        print(f"  • Minimum: ₹{min(prices):,.2f}")
        print(f"  • Maximum: ₹{max(prices):,.2f}")
        print(f"  • Average: ₹{sum(prices)/len(prices):,.2f}")
    
    print("\n" + "=" * 70)
    print("Data loading completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    load_sample_data()
